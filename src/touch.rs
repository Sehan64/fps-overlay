// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Input-channel ownership and event translation, separate from presentation.
use crate::{dispatcher, ffi, input, layout_name, model::Model, now_ns, tier_name, AttachMode};
use std::io::{self, Error, ErrorKind};
use std::time::Instant;

pub const NAME: &std::ffi::CStr = c"fps_overlay";

pub struct Channel {
    handle: *mut ffi::fpsi_input,
    fd: i32,
    wire: input::Wire,
    base: Option<usize>,
    acks: input::PendingAcks,
}

#[derive(Default)]
pub struct Changes {
    pub moved: bool,
    pub save: bool,
}

impl Channel {
    pub fn open(
        layer: *mut ffi::fpsi_layer,
        mode: AttachMode,
        region: dispatcher::Region,
    ) -> Result<Self, String> {
        let mut fd = -1;
        let handle = unsafe { ffi::fpsi_input_open(NAME.as_ptr().cast(), &mut fd) };
        if handle.is_null() {
            return Err("invalid input channel".into());
        }
        let mut channel = Self {
            handle,
            fd,
            wire: input::Wire::Sdk36,
            base: None,
            acks: Default::default(),
        };
        let (mut tier, mut layout) = (0, -1);
        let rc = unsafe {
            ffi::fpsi_layer_attach_input(
                layer,
                handle,
                c"com.xarena.fpsoverlay".as_ptr().cast(),
                ffi::getpid(),
                ffi::getuid() as i32,
                mode as i32,
                &mut tier,
                &mut layout,
            )
        };
        let failure = if rc != 0 || fd < 0 || !(1..=3).contains(&tier) || !(0..=1).contains(&layout)
        {
            Some("attach failed")
        } else if !dispatcher::verify(NAME.to_str().unwrap(), Some(region)) {
            Some("dispatcher did not confirm bounded input")
        } else {
            None
        };
        if let Some(reason) = failure {
            let removed = channel.detach(layer);
            return Err(format!("{reason} rc={rc} detach={removed}"));
        }
        if tier == 1 {
            channel.base = Some(input::pointer_base_for_layout(layout));
        }
        log_line!("input attached fd={fd} attachRc={rc} tier={} layout={} pointerBase={:?} dispatcher=verified",
            tier_name(tier), layout_name(layout), channel.base);
        Ok(channel)
    }

    pub fn detach(self, layer: *mut ffi::fpsi_layer) -> i32 {
        unsafe { ffi::fpsi_input_detach(layer, self.handle) }
    }

    pub fn poll(&self, timeout: i32) -> io::Result<(ffi::PollFd, i32)> {
        let mut events = if self.acks.is_full() { 0 } else { libc::POLLIN };
        if !self.acks.is_empty() {
            events |= libc::POLLOUT;
        }
        Ok((
            ffi::PollFd {
                fd: self.fd,
                events,
                revents: 0,
            },
            self.acks.poll_ms(Instant::now(), timeout)?,
        ))
    }

    pub fn service(
        &mut self,
        events: i16,
        mdl: &mut Model,
        refresh: impl FnMut(&mut Model) -> io::Result<()>,
    ) -> io::Result<Changes> {
        self.receive(events, mdl, refresh).inspect_err(|_| {
            mdl.on_cancel();
        })
    }

    fn receive(
        &mut self,
        events: i16,
        mdl: &mut Model,
        mut refresh: impl FnMut(&mut Model) -> io::Result<()>,
    ) -> io::Result<Changes> {
        if events & (libc::POLLHUP | libc::POLLERR | libc::POLLNVAL) != 0 {
            return Err(Error::other("input channel disconnected"));
        }
        let mut changes = Changes::default();
        if events & libc::POLLOUT != 0 {
            self.acks.flush(self.fd)?;
        }
        if events & libc::POLLIN == 0 {
            return Ok(changes);
        }
        // Limit each wake so a continuous producer can't starve timers or stop.
        let mut buf = [0u8; 4096];
        for _ in 0..32 {
            if self.acks.is_full() {
                break;
            }
            let n = unsafe {
                ffi::recv(
                    self.fd,
                    buf.as_mut_ptr(),
                    buf.len(),
                    libc::MSG_DONTWAIT | libc::MSG_TRUNC,
                )
            };
            if n < 0 {
                let e = Error::last_os_error();
                match e.kind() {
                    ErrorKind::Interrupted => continue,
                    ErrorKind::WouldBlock => break,
                    _ => return Err(e),
                }
            }
            if n == 0 {
                return Err(Error::other("input channel closed"));
            }
            // MSG_TRUNC reports the original length. All supported packets
            // fit here. Never interpret the prefix of a larger datagram.
            let pkt = &buf[..(n as usize).min(buf.len())];
            let consume = now_ns().ok_or_else(|| Error::other("input clock unavailable"))?;
            let (seq, decoded) = match self.wire.frame(pkt) {
                input::Frame::Timeline => continue,
                input::Frame::Motion(seq) => (
                    seq,
                    motion(
                        self.wire,
                        pkt,
                        &mut self.base,
                        mdl,
                        &mut changes,
                        &mut refresh,
                    ),
                ),
                input::Frame::Other(seq) => (seq, Ok(false)),
                input::Frame::Invalid(Some(seq)) => {
                    let reason = if pkt.starts_with(&input::TYPE_MOTION.to_le_bytes()) {
                        "invalid motion packet"
                    } else {
                        "invalid input packet"
                    };
                    (seq, Err(Error::other(reason)))
                }
                input::Frame::Invalid(None) => return Err(Error::other("invalid input header")),
            };
            // A sequenced malformed event still gets a negative FINISHED when
            // the socket permits it. Never guess a new layout on this channel.
            self.acks
                .push(self.wire, seq, matches!(decoded, Ok(true)), consume)?;
            self.acks.flush(self.fd)?;
            decoded?;
        }
        Ok(changes)
    }
}

fn motion(
    wire: input::Wire,
    pkt: &[u8],
    base: &mut Option<usize>,
    mdl: &mut Model,
    changes: &mut Changes,
    refresh: &mut impl FnMut(&mut Model) -> io::Result<()>,
) -> io::Result<bool> {
    let bad = || Error::new(ErrorKind::InvalidData, "invalid motion packet");
    // A DOWN can arrive just after rotation and before the display timer.
    // Use current logical bounds to validate the entire packet.
    if input::starts_gesture(pkt) {
        refresh(mdl)?;
    }
    let pointers = wire
        .motion(pkt, base, mdl.disp_w, mdl.disp_h)
        .ok_or_else(bad)?;
    let mo = pointers.first();
    if let Some(id) = mdl.active_pointer() {
        if matches!(mo.action_masked, 1 | 5 | 6) && pointers.by_id(id).is_none() {
            return Err(bad());
        }
    }
    match mo.action_masked {
        0 => mdl.on_down(mo.pointer_id, mo.x, mo.y),
        1 | 6 => {
            let lifted = if mo.action_masked == 1 {
                mo
            } else {
                pointers
                    .at(mo.action_pointer_index as usize)
                    .ok_or_else(bad)?
            };
            let dragged = mdl.lift_at(lifted.pointer_id, lifted.x, lifted.y);
            changes.moved |= dragged;
            changes.save |= dragged;
        }
        2 => {
            if let Some(id) = mdl.active_pointer() {
                let active = pointers.by_id(id).ok_or_else(bad)?;
                changes.moved |= mdl.on_move_active(active.x, active.y).is_some();
            }
        }
        3 => {
            changes.save |= mdl.on_cancel();
        }
        5 => {} // Additional fingers never take the drag.
        _ => return Ok(false),
    }
    Ok(true)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::os::fd::{AsRawFd, FromRawFd, OwnedFd};

    #[test]
    fn down_after_rotation_validates_against_new_bounds_and_pins_layout() {
        let mut pkt = include_bytes!("../tests/fixtures/motion_down.bin").to_vec();
        pkt[200..204].copy_from_slice(&2200f32.to_le_bytes());
        let mut mdl = Model::new(40., 300., 500., 125., 1224., 2720., 10.);
        let mut base = None;
        let mut changes = Changes::default();
        motion(
            input::Wire::Sdk36,
            &pkt,
            &mut base,
            &mut mdl,
            &mut changes,
            &mut |m| {
                m.resize_display(2720., 1224.);
                Ok(())
            },
        )
        .unwrap();
        assert_eq!(mdl.active_pointer(), Some(0));
        pkt.drain(168..184);
        pkt[68..72].copy_from_slice(&2i32.to_le_bytes());
        assert!(motion(
            input::Wire::Sdk36,
            &pkt,
            &mut base,
            &mut mdl,
            &mut changes,
            &mut |_| Ok(())
        )
        .is_err());
    }

    fn pair(wire: input::Wire) -> (OwnedFd, OwnedFd, Channel) {
        let mut fds = [-1; 2];
        assert_eq!(
            unsafe {
                libc::socketpair(
                    libc::AF_UNIX,
                    libc::SOCK_SEQPACKET | libc::SOCK_NONBLOCK,
                    0,
                    fds.as_mut_ptr(),
                )
            },
            0
        );
        let reader = unsafe { OwnedFd::from_raw_fd(fds[0]) };
        let writer = unsafe { OwnedFd::from_raw_fd(fds[1]) };
        let channel = Channel {
            handle: std::ptr::null_mut(),
            fd: reader.as_raw_fd(),
            wire,
            base: None,
            acks: Default::default(),
        };
        (reader, writer, channel)
    }

    // Exercise the actual receiver and FINISHED path, including two fingers
    // that swap array positions. Only the extra pointer is synthesized.
    #[test]
    fn seqpacket_drag_cancel_and_malformed_input() {
        let (_reader, writer, mut channel) = pair(input::Wire::Sdk36);
        let mut mdl = Model::new(40., 300., 500., 125., 1224., 2720., 10.);
        let mut seq = 0u32;
        let mut deliver = |m: &mut Model, action: i32, fingers: &[(i32, f32)], valid: bool| {
            seq += 1;
            let down = include_bytes!("../tests/fixtures/motion_down.bin");
            let mut pkt = down[..184].to_vec();
            pkt[4..8].copy_from_slice(&seq.to_le_bytes());
            pkt[12..16].copy_from_slice(&(fingers.len() as u32).to_le_bytes());
            pkt[68..72].copy_from_slice(&action.to_le_bytes());
            for &(id, x) in fingers {
                let mut ptr = down[184..].to_vec();
                ptr[..4].copy_from_slice(&id.to_le_bytes());
                ptr[16..20].copy_from_slice(&x.to_le_bytes());
                pkt.extend(ptr);
            }
            let fd = writer.as_raw_fd();
            assert_eq!(
                unsafe { libc::send(fd, pkt.as_ptr().cast(), pkt.len(), 0) },
                pkt.len() as isize
            );
            let result = channel.service(libc::POLLIN, m, |_| Ok(()));
            let mut ack = [0u8; 32];
            assert_eq!(
                unsafe { libc::recv(fd, ack.as_mut_ptr().cast(), ack.len(), 0) },
                24
            );
            assert_eq!(&ack[..16], &input::ack_packet(seq, valid, 0)[..16]);
            assert!(i64::from_le_bytes(ack[16..24].try_into().unwrap()) > 0);
            assert_eq!(result.is_ok(), valid);
            result.unwrap_or_default()
        };
        let a = [(7, 200.)];
        let ab = [(7, 200.), (3, 270.)];
        let ba = [(3, 280.), (7, 300.)];
        deliver(&mut mdl, 0, &a, true);
        deliver(&mut mdl, 0x105, &ab, true);
        assert!(deliver(&mut mdl, 2, &ba, true).moved);
        assert_eq!(mdl.x, 140.);
        let lift = deliver(&mut mdl, 0x106, &[(3, 280.), (7, 312.)], true);
        assert!(lift.save && lift.moved);
        assert_eq!(mdl.x, 152.);
        assert!(!deliver(&mut mdl, 2, &[(3, 400.)], true).moved);
        deliver(&mut mdl, 1, &[(3, 400.)], true);
        deliver(&mut mdl, 0, &a, true);
        deliver(&mut mdl, 0x105, &ab, true);
        assert!(!deliver(&mut mdl, 6, &ba, true).save);
        assert!(deliver(&mut mdl, 2, &[(7, 230.)], true).moved);
        assert!(deliver(&mut mdl, 3, &[(7, 230.)], true).save);
        assert_eq!(mdl.active_pointer(), None);
        assert_eq!(mdl.x, 182.);
        deliver(&mut mdl, 0, &a, true);
        deliver(&mut mdl, 2, &[(7, 268.)], true);
        let lift = deliver(&mut mdl, 1, &[(7, 280.)], true);
        assert!(lift.save && lift.moved);
        assert_eq!(mdl.x, 262.);
        deliver(&mut mdl, 0, &a, true);
        assert!(!deliver(&mut mdl, 1, &[(7, 280.)], true).save);
        deliver(&mut mdl, 0x206, &ba, false);
        deliver(&mut mdl, 0, &a, true);
        deliver(&mut mdl, 2, &[(3, 420.)], false);
        assert_eq!(mdl.x, 262.);
        drop(writer);
        assert!(channel
            .service(libc::POLLHUP, &mut mdl, |_| Ok(()))
            .is_err());
    }

    fn send(fd: i32, bytes: &[u8]) {
        assert_eq!(
            unsafe { libc::send(fd, bytes.as_ptr().cast(), bytes.len(), libc::MSG_NOSIGNAL) },
            bytes.len() as isize
        );
    }

    fn focus(wire: input::Wire, seq: u32) -> Vec<u8> {
        let mut bytes = vec![
            0;
            match wire {
                input::Wire::Sdk30 => 24,
                input::Wire::Sdk37Qpr2 => 20,
                _ => 16,
            }
        ];
        bytes[0] = 3;
        let offset = if wire == input::Wire::Sdk30 { 8 } else { 4 };
        bytes[offset..offset + 4].copy_from_slice(&seq.to_le_bytes());
        bytes
    }

    fn ack(fd: i32, wire: input::Wire, seq: u32, before: i64) {
        let mut bytes = [0; 32];
        let n = unsafe { libc::recv(fd, bytes.as_mut_ptr().cast(), bytes.len(), libc::MSG_TRUNC) };
        if wire == input::Wire::Sdk30 {
            assert_eq!(n, 16);
            let mut expected = [0; 16];
            expected[0] = 2;
            expected[8..12].copy_from_slice(&seq.to_le_bytes());
            assert_eq!(&bytes[..16], &expected);
        } else {
            assert_eq!(n, 24);
            let time = i64::from_le_bytes(bytes[16..24].try_into().unwrap());
            assert!(time > 0 && time <= before);
            assert_eq!(&bytes[..24], &input::ack_packet(seq, false, time));
        }
    }

    #[test]
    fn all_wires_keep_reply_order_and_receipt_time_across_backpressure() {
        for wire in input::Wire::all() {
            let (_reader, peer, mut channel) = pair(wire);
            let fd = peer.as_raw_fd();
            let mut mdl = Model::new(40., 300., 500., 125., 1224., 2720., 10.);
            let mut pad = [0u8; 24];
            let mut queued = 0;
            while unsafe { libc::send(channel.fd, pad.as_ptr().cast(), pad.len(), 0) } >= 0 {
                queued += 1;
            }
            assert_eq!(Error::last_os_error().kind(), ErrorKind::WouldBlock);
            for seq in 1..=33 {
                send(fd, &focus(wire, seq));
            }
            channel.service(libc::POLLIN, &mut mdl, |_| Ok(())).unwrap();
            let before = now_ns().unwrap();
            let (poll, timeout) = channel.poll(1000).unwrap();
            assert_eq!(poll.events, libc::POLLOUT);
            assert!((0..=250).contains(&timeout));
            for _ in 0..queued {
                assert_eq!(
                    unsafe { libc::recv(fd, pad.as_mut_ptr().cast(), pad.len(), 0) },
                    24
                );
            }
            channel
                .service(libc::POLLOUT, &mut mdl, |_| Ok(()))
                .unwrap();
            for seq in 1..=32 {
                ack(fd, wire, seq, before);
            }
            assert_eq!(channel.poll(1000).unwrap().0.events, libc::POLLIN);
            channel.service(libc::POLLIN, &mut mdl, |_| Ok(())).unwrap();
            ack(fd, wire, 33, now_ns().unwrap());
        }
    }

    #[test]
    fn mouse_and_pen_hover_neither_break_a_drag_nor_choose_its_layout() {
        let wire = input::Wire::Sdk36;
        let (_reader, peer, mut channel) = pair(wire);
        let mut mdl = Model::new(40., 300., 500., 125., 1224., 2720., 10.);
        mdl.on_down(1, 80., 360.);
        let mut pkt = include_bytes!("../tests/fixtures/motion_down.bin").to_vec();
        pkt[68..72].copy_from_slice(&7u32.to_le_bytes());
        for source in [0x2002u32, 0x4002, 0x8002] {
            pkt[4..8].copy_from_slice(&source.to_le_bytes());
            pkt[28..32].copy_from_slice(&source.to_le_bytes());
            send(peer.as_raw_fd(), &pkt);
            channel
                .service(libc::POLLIN, &mut mdl, |_| panic!())
                .unwrap();
            ack(peer.as_raw_fd(), wire, source, now_ns().unwrap());
            assert_eq!(mdl.active_pointer(), Some(1));
            assert_eq!(channel.base, None);
        }
    }

    #[test]
    fn timeline_gets_no_reply_and_invalid_dispatch_cancels_drag() {
        for wire in input::Wire::all() {
            let (_reader, peer, mut channel) = pair(wire);
            let fd = peer.as_raw_fd();
            let mut mdl = Model::new(40., 300., 500., 125., 1224., 2720., 10.);
            let mut timeline = [0u8; 32];
            timeline[0] = 6;
            timeline[16] = 1;
            timeline[24] = 2;
            if wire != input::Wire::Sdk30 {
                send(fd, &timeline);
            }
            send(fd, &focus(wire, 20));
            channel.service(libc::POLLIN, &mut mdl, |_| Ok(())).unwrap();
            ack(fd, wire, 20, now_ns().unwrap());
            let mut bad = focus(wire, 21);
            for len in [bad.len() - 1, bad.len() + 1, 8192] {
                bad.resize(len, 0);
                mdl.on_down(1, 80., 360.);
                send(fd, &bad);
                assert!(channel.service(libc::POLLIN, &mut mdl, |_| Ok(())).is_err());
                assert_eq!(mdl.active_pointer(), None);
                ack(fd, wire, 21, now_ns().unwrap());
            }
            timeline[24] = 1;
            send(fd, &timeline);
            assert!(channel.service(libc::POLLIN, &mut mdl, |_| Ok(())).is_err());
            assert_eq!(
                unsafe { libc::recv(fd, timeline.as_mut_ptr().cast(), timeline.len(), 0) },
                -1
            );
            assert_eq!(Error::last_os_error().kind(), ErrorKind::WouldBlock);
            mdl.on_down(1, 80., 360.);
            drop(peer);
            assert!(channel
                .service(libc::POLLHUP, &mut mdl, |_| Ok(()))
                .is_err());
            assert_eq!(mdl.active_pointer(), None);
        }
    }
}
