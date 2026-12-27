// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Native InputMessage framing and FINISHED replies. See docs/research/input.md.
use std::time::{Duration, Instant};

mod motion;
#[cfg(test)]
mod replay;
pub use motion::{pointer_base_for_layout, starts_gesture};

pub const TYPE_MOTION: u32 = 1;
const TYPE_FINISHED: u32 = 2;
const TYPE_TIMELINE: u32 = 6;

/// Chosen once for the input channel. Source-only layouts must not be
/// selectable without captured traffic and dispatcher evidence.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Wire {
    #[cfg(test)]
    Sdk30,
    #[cfg(test)]
    Sdk31 {
        rotated: bool,
    },
    #[cfg(test)]
    Sdk32 {
        rotated: bool,
    },
    #[cfg(test)]
    Sdk33,
    #[cfg(test)]
    Sdk34,
    #[cfg(test)]
    Sdk35,
    Sdk36,
    #[cfg(test)]
    Sdk36Qpr2,
    #[cfg(test)]
    Sdk37,
    #[cfg(test)]
    Sdk37Qpr2,
}

#[derive(Debug, PartialEq, Eq)]
pub enum Frame {
    Motion(u32),
    Other(u32),
    Timeline,
    /// Only a usable dispatch sequence may receive a negative FINISHED.
    Invalid(Option<u32>),
}

fn word(pkt: &[u8], at: usize) -> Option<u32> {
    Some(u32::from_le_bytes(pkt.get(at..at + 4)?.try_into().ok()?))
}

impl Wire {
    #[cfg(test)]
    pub fn all() -> [Self; 10] {
        [
            Self::Sdk30,
            Self::Sdk31 { rotated: false },
            Self::Sdk32 { rotated: false },
            Self::Sdk33,
            Self::Sdk34,
            Self::Sdk35,
            Self::Sdk36,
            Self::Sdk36Qpr2,
            Self::Sdk37,
            Self::Sdk37Qpr2,
        ]
    }

    fn sequence(self, pkt: &[u8]) -> Option<u32> {
        #[cfg(test)]
        if self == Self::Sdk30 {
            // This header word is padding, not the sequence. Don't accidentally
            // acknowledge a newer packet by its event ID.
            if word(pkt, 4)? != 0 {
                return None;
            }
            return word(pkt, 8);
        }
        word(pkt, 4)
    }

    pub fn frame(self, pkt: &[u8]) -> Frame {
        let (Some(kind), Some(seq)) = (word(pkt, 0), self.sequence(pkt)) else {
            return Frame::Invalid(None);
        };
        // Neither consumer response can itself receive a FINISHED. Check
        // TIMELINE before requiring a nonzero dispatch sequence.
        if kind == TYPE_TIMELINE {
            #[cfg(test)]
            if self == Self::Sdk30 {
                return Frame::Invalid(None);
            }
            if seq == 0 && pkt.len() == 32 {
                let gpu = i64::from_le_bytes(pkt[16..24].try_into().unwrap());
                let present = i64::from_le_bytes(pkt[24..32].try_into().unwrap());
                if present > gpu {
                    return Frame::Timeline;
                }
            }
            return Frame::Invalid(None);
        }
        if kind == TYPE_FINISHED || seq == 0 {
            return Frame::Invalid(None);
        }
        let size = match (self, kind) {
            (_, 0) => 104, // KEY
            (_, TYPE_MOTION) if self.motion_layout(pkt).is_some() => {
                // Mouse and stylus hover events may share this channel. Their
                // coordinates use different rules; reply unhandled without
                // changing the active touch or pinning a layout from them.
                return if matches!(word(pkt, 28), Some(0x2002 | 0x4002 | 0x8002)) {
                    Frame::Other(seq)
                } else {
                    Frame::Motion(seq)
                };
            }
            #[cfg(test)]
            (Self::Sdk30, 3) => 24,
            #[cfg(test)]
            (Self::Sdk30, _) => return Frame::Invalid(Some(seq)),
            #[cfg(test)]
            (Self::Sdk31 { .. } | Self::Sdk32 { .. }, 7) => return Frame::Invalid(Some(seq)),
            #[cfg(test)]
            (Self::Sdk37Qpr2, 3) => 20,
            #[cfg(test)]
            (Self::Sdk37Qpr2, 5) => 32,
            (_, 3 | 4 | 7) => 16, // FOCUS, CAPTURE, TOUCH_MODE
            (_, 5) => 24,         // DRAG
            _ => return Frame::Invalid(Some(seq)),
        };
        if pkt.len() == size {
            Frame::Other(seq)
        } else {
            Frame::Invalid(Some(seq))
        }
    }
}

enum Finished {
    #[cfg(test)]
    Legacy([u8; 16]),
    Timed([u8; 24]),
}

impl Finished {
    fn new(wire: Wire, seq: u32, handled: bool, consume_ns: i64) -> Self {
        match wire {
            #[cfg(test)]
            Wire::Sdk30 => {
                let mut packet = [0; 16];
                packet[..4].copy_from_slice(&TYPE_FINISHED.to_le_bytes());
                packet[8..12].copy_from_slice(&seq.to_le_bytes());
                packet[12..].copy_from_slice(&u32::from(handled).to_le_bytes());
                Self::Legacy(packet)
            }
            _ => Self::Timed(ack_packet(seq, handled, consume_ns)),
        }
    }

    fn bytes(&self) -> &[u8] {
        match self {
            #[cfg(test)]
            Self::Legacy(packet) => packet,
            Self::Timed(packet) => packet,
        }
    }
}

pub fn ack_packet(seq: u32, handled: bool, consume_ns: i64) -> [u8; 24] {
    let mut msg = [0u8; 24];
    msg[0..4].copy_from_slice(&TYPE_FINISHED.to_le_bytes());
    msg[4..8].copy_from_slice(&seq.to_le_bytes());
    msg[8] = handled as u8;
    msg[16..24].copy_from_slice(&consume_ns.to_le_bytes());
    msg
}

/// Retain complete seqpacket acknowledgements across EAGAIN and poll timeouts.
/// The main loop requests POLLOUT only while this queue is nonempty.
#[derive(Default)]
pub struct PendingAcks {
    packets: std::collections::VecDeque<(Instant, Finished)>,
}

impl PendingAcks {
    const LIMIT: usize = 32;
    const MAX_AGE: Duration = Duration::from_millis(250);

    pub fn push(
        &mut self,
        wire: Wire,
        seq: u32,
        handled: bool,
        consume_ns: i64,
    ) -> std::io::Result<()> {
        if seq == 0 {
            return Err(std::io::Error::other("invalid input sequence"));
        }
        if self.is_full() {
            return Err(std::io::Error::other("acknowledgement queue full"));
        }
        self.packets.push_back((
            Instant::now() + Self::MAX_AGE,
            Finished::new(wire, seq, handled, consume_ns),
        ));
        Ok(())
    }

    pub fn poll_ms(&self, now: Instant, timeout: i32) -> std::io::Result<i32> {
        let Some((due, _)) = self.packets.front() else {
            return Ok(timeout);
        };
        if now >= *due {
            return Err(std::io::Error::new(
                std::io::ErrorKind::TimedOut,
                "input acknowledgement stalled",
            ));
        }
        let ms = (*due - now).as_millis().max(1) as i32;
        Ok(if timeout < 0 { ms } else { timeout.min(ms) })
    }

    pub fn is_empty(&self) -> bool {
        self.packets.is_empty()
    }

    pub fn is_full(&self) -> bool {
        self.packets.len() >= Self::LIMIT
    }

    pub fn flush(&mut self, fd: i32) -> std::io::Result<()> {
        self.flush_with(|packet| {
            let n = unsafe {
                libc::send(
                    fd,
                    packet.as_ptr().cast(),
                    packet.len(),
                    libc::MSG_DONTWAIT | libc::MSG_NOSIGNAL,
                )
            };
            if n < 0 {
                Err(std::io::Error::last_os_error())
            } else {
                Ok(n as usize)
            }
        })
    }

    fn flush_with(
        &mut self,
        mut send: impl FnMut(&[u8]) -> std::io::Result<usize>,
    ) -> std::io::Result<()> {
        use std::io::{Error, ErrorKind};
        while let Some((_, packet)) = self.packets.front() {
            self.poll_ms(Instant::now(), 0)?;
            let packet = packet.bytes();
            match send(packet) {
                Ok(n) if n == packet.len() => {
                    self.packets.pop_front();
                }
                Ok(_) => {
                    return Err(Error::new(
                        ErrorKind::WriteZero,
                        "short input acknowledgement send",
                    ))
                }
                Err(e) if e.kind() == ErrorKind::Interrupted => continue,
                Err(e) if e.kind() == ErrorKind::WouldBlock => return Ok(()),
                Err(e) => return Err(e),
            }
        }
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn parse_motion(pkt: &[u8]) -> Option<motion::Motion> {
        Some(
            Wire::Sdk36
                .motion(pkt, &mut Some(184), 1224., 2720.)?
                .first(),
        )
    }

    fn detect_pointer_base(pkt: &[u8], width: f32, height: f32) -> Option<usize> {
        let mut pinned = None;
        Wire::Sdk36.motion(pkt, &mut pinned, width, height)?;
        pinned
    }

    fn check(bytes: &[u8], action: i32, x: f32, y: f32) {
        let m = parse_motion(bytes).expect("parse");
        assert_eq!(m.action_masked, action);
        assert!((m.x - x).abs() < 0.01, "x {} vs {}", m.x, x);
        assert!((m.y - y).abs() < 0.01, "y {} vs {}", m.y, y);
    }

    #[test]
    fn golden_portrait() {
        check(
            include_bytes!("../tests/fixtures/motion_down.bin"),
            0,
            200.0,
            360.0,
        );
        check(
            include_bytes!("../tests/fixtures/motion_up.bin"),
            1,
            600.0,
            650.0,
        );
        let mid = parse_motion(include_bytes!("../tests/fixtures/motion_move_mid.bin")).unwrap();
        assert_eq!(mid.action_masked, 2);
        assert!((mid.x - 393.6).abs() < 0.1);
    }

    #[test]
    fn golden_landscape() {
        check(
            include_bytes!("../tests/fixtures/landscape_down.bin"),
            0,
            200.0,
            360.0,
        );
        check(
            include_bytes!("../tests/fixtures/landscape_move_mid.bin"),
            2,
            394.40,
            500.94,
        );
        check(
            include_bytes!("../tests/fixtures/landscape_up.bin"),
            1,
            600.0,
            650.0,
        );
    }

    #[test]
    fn golden_reverse_landscape() {
        check(
            include_bytes!("../tests/fixtures/reverse_down.bin"),
            0,
            200.0,
            360.0,
        );
        check(
            include_bytes!("../tests/fixtures/reverse_move_mid.bin"),
            2,
            393.60,
            500.36,
        );
        check(
            include_bytes!("../tests/fixtures/reverse_up.bin"),
            1,
            600.0,
            650.0,
        );
    }

    #[test]
    fn rejects_truncated_and_nonmotion() {
        assert!(parse_motion(&[0u8; 32]).is_none());
        let mut v = include_bytes!("../tests/fixtures/motion_down.bin").to_vec();
        v[0] = 0; // KEY type
        assert!(parse_motion(&v).is_none());
    }

    #[test]
    fn rejects_incomplete_records_and_invalid_pointer_counts() {
        let golden = include_bytes!("../tests/fixtures/motion_down.bin");
        for len in 0..golden.len() {
            assert!(
                parse_motion(&golden[..len]).is_none(),
                "accepted length {}",
                len
            );
            assert!(detect_pointer_base(&golden[..len], 1224.0, 2720.0).is_none());
        }
        for count in [0u32, 2, 16, 17, u32::MAX] {
            let mut pkt = golden.to_vec();
            pkt[12..16].copy_from_slice(&count.to_le_bytes());
            assert!(parse_motion(&pkt).is_none(), "accepted count {}", count);
            assert!(detect_pointer_base(&pkt, 1224.0, 2720.0).is_none());
        }
        let mut trailing = golden.to_vec();
        trailing.push(0);
        assert!(parse_motion(&trailing).is_none());
        assert!(detect_pointer_base(&trailing, 1224.0, 2720.0).is_none());
        let two = synthetic_two_pointer_packet(2);
        assert!(Wire::Sdk36
            .motion(&two, &mut Some(184), 1224., 2720.)
            .unwrap()
            .at(2)
            .is_none());
        assert!(Wire::Sdk36
            .motion(&two, &mut Some(184), 1224., 2720.)
            .unwrap()
            .at(usize::MAX)
            .is_none());
        let bad_index = synthetic_two_pointer_packet(6 | (2 << 8));
        assert!(parse_motion(&bad_index).is_none());
    }

    #[test]
    fn rejects_duplicate_ids_and_unsupported_fixed_body() {
        let mut pkt = synthetic_two_pointer_packet(2);
        pkt[328..332].copy_from_slice(&7i32.to_le_bytes());
        assert!(parse_motion(&pkt).is_none());
        assert!(detect_pointer_base(&pkt, 1224.0, 2720.0).is_none());
        let mut unsupported = include_bytes!("../tests/fixtures/motion_down.bin").to_vec();
        unsupported.drain(168..184);
        unsupported.drain(160..168); // no supported layout has a 152-byte fixed body
        assert!(detect_pointer_base(&unsupported, 1224.0, 2720.0).is_none());
    }

    #[test]
    fn ack_layout() {
        let a = ack_packet(0x11223344, true, 123_456_789);
        assert_eq!(
            u32::from_le_bytes(a[0..4].try_into().unwrap()),
            TYPE_FINISHED
        );
        assert_eq!(u32::from_le_bytes(a[4..8].try_into().unwrap()), 0x11223344);
        assert_eq!(a[8], 1);
        assert_eq!(
            i64::from_le_bytes(a[16..24].try_into().unwrap()),
            123_456_789
        );
    }

    #[test]
    fn ack_queue_retains_packets_until_whole_send_succeeds() {
        use std::io::{Error, ErrorKind};
        let mut queue = PendingAcks::default();
        queue.push(Wire::Sdk36, 1, true, 100).unwrap();
        queue.push(Wire::Sdk36, 2, false, 200).unwrap();
        let mut sent = Vec::new();
        queue
            .flush_with(|packet| {
                if sent.is_empty() {
                    sent.push(packet.to_vec());
                    Ok(24)
                } else {
                    Err(Error::from(ErrorKind::WouldBlock))
                }
            })
            .unwrap();
        for _ in 0..25 {
            queue
                .flush_with(|_| Err(Error::from(ErrorKind::WouldBlock)))
                .unwrap();
            assert!(!queue.is_empty()); // arbitrary numbers of poll timeouts
        }
        assert!(queue.flush_with(|_| Ok(12)).is_err());
        assert!(!queue.is_empty());
        let mut interrupted = false;
        queue
            .flush_with(|packet| {
                if !interrupted {
                    interrupted = true;
                    return Err(Error::from(ErrorKind::Interrupted));
                }
                sent.push(packet.to_vec());
                Ok(24)
            })
            .unwrap();
        assert!(queue.is_empty());
        assert_eq!(
            sent,
            vec![ack_packet(1, true, 100), ack_packet(2, false, 200)]
        );
    }

    #[test]
    fn backpressure_cannot_extend_deadline_or_grow_queue() {
        let mut q = PendingAcks::default();
        let before = Instant::now();
        q.push(Wire::Sdk36, 1, true, 1).unwrap();
        let after = Instant::now();
        for seq in 2..=32 {
            q.push(Wire::Sdk36, seq, true, 1).unwrap();
        }
        assert!(q.push(Wire::Sdk36, 33, true, 1).is_err());
        assert!(q.poll_ms(after, -1).unwrap() <= 250);
        assert_eq!(q.poll_ms(before, 5).unwrap(), 5);
        assert_eq!(
            q.poll_ms(after + Duration::from_millis(250), -1)
                .unwrap_err()
                .kind(),
            std::io::ErrorKind::TimedOut
        );
    }

    #[test]
    fn validate_every_pointer_and_action_on_both_layouts() {
        for base in [168, 184] {
            let packet = |action| {
                let mut p = synthetic_two_pointer_packet(action);
                p.drain(base..184);
                p
            };
            for bad in [0, 1, 0x102, 0x206, -1, 13] {
                assert!(Wire::Sdk36
                    .motion(&packet(bad), &mut Some(base), 1224., 2720.)
                    .is_none());
            }
            let valid = packet(0x105);
            assert_eq!(detect_pointer_base(&valid, 1224., 2720.), Some(base));
            for (off, value) in [
                (base + 144 + 12, 0x80000000u32),
                (base + 144 + 16, f32::NAN.to_bits()),
                (base + 144 + 20, 4000f32.to_bits()),
                (144, 0),
            ] {
                let mut bad = valid.clone();
                bad[off..off + 4].copy_from_slice(&value.to_le_bytes());
                assert!(detect_pointer_base(&bad, 1224., 2720.).is_none());
            }
        }
    }

    #[test]
    fn ack_queue_survives_real_seqpacket_backpressure() {
        use std::os::fd::{AsRawFd, FromRawFd, OwnedFd};
        let mut fds = [-1; 2];
        assert_eq!(
            unsafe {
                libc::socketpair(
                    libc::AF_UNIX,
                    libc::SOCK_SEQPACKET | libc::SOCK_NONBLOCK | libc::SOCK_CLOEXEC,
                    0,
                    fds.as_mut_ptr(),
                )
            },
            0
        );
        let sender = unsafe { OwnedFd::from_raw_fd(fds[0]) };
        let receiver = unsafe { OwnedFd::from_raw_fd(fds[1]) };
        let filler = [0u8; 24];
        loop {
            let n = unsafe {
                libc::send(
                    sender.as_raw_fd(),
                    filler.as_ptr().cast(),
                    24,
                    libc::MSG_DONTWAIT | libc::MSG_NOSIGNAL,
                )
            };
            if n < 0 {
                assert_eq!(
                    std::io::Error::last_os_error().kind(),
                    std::io::ErrorKind::WouldBlock
                );
                break;
            }
            assert_eq!(n, 24);
        }
        let mut queue = PendingAcks::default();
        queue.push(Wire::Sdk36, 10, true, 1000).unwrap();
        queue.push(Wire::Sdk36, 11, false, 2000).unwrap();
        queue.flush(sender.as_raw_fd()).unwrap();
        assert!(!queue.is_empty());
        let mut packet = [0u8; 24];
        let recv = |buf: &mut [u8]| unsafe {
            libc::recv(
                receiver.as_raw_fd(),
                buf.as_mut_ptr().cast(),
                buf.len(),
                libc::MSG_DONTWAIT,
            )
        };
        while recv(&mut packet) > 0 {}
        queue.flush(sender.as_raw_fd()).unwrap();
        assert!(queue.is_empty());
        for expected in [ack_packet(10, true, 1000), ack_packet(11, false, 2000)] {
            assert_eq!(recv(&mut packet), 24);
            assert_eq!(packet, expected);
        }
        // Closing alone can race with fork in another test: CLOEXEC only closes that copy at exec time.
        assert_eq!(
            unsafe { libc::shutdown(receiver.as_raw_fd(), libc::SHUT_RDWR) },
            0
        );
        drop(receiver);
        queue.push(Wire::Sdk36, 12, false, 3000).unwrap();
        assert!(queue.flush(sender.as_raw_fd()).is_err());
        assert!(!queue.is_empty()); // peer close is reported, never silently dropped
    }

    fn synthetic_two_pointer_packet(action: i32) -> Vec<u8> {
        // Header 184B (type@0, action@68, identity transform@144), then two
        // 144B pointers: id, coords bits (X=bit63, Y=bit62), values X,Y.
        let mut pkt = vec![0u8; 184 + 2 * 144];
        pkt[0..4].copy_from_slice(&TYPE_MOTION.to_le_bytes());
        pkt[4..8].copy_from_slice(&1u32.to_le_bytes());
        pkt[28..32].copy_from_slice(&0x1002u32.to_le_bytes());
        pkt[104..108].copy_from_slice(&1f32.to_le_bytes());
        pkt[116..120].copy_from_slice(&1f32.to_le_bytes());
        pkt[12..16].copy_from_slice(&2u32.to_le_bytes());
        pkt[68..72].copy_from_slice(&action.to_le_bytes());
        let ident: [f32; 6] = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0];
        for (i, v) in ident.iter().enumerate() {
            pkt[144 + i * 4..148 + i * 4].copy_from_slice(&v.to_le_bytes());
        }
        for (slot, (pid, x, y)) in [(7i32, 100.0f32, 360.0f32), (9, 250.0, 380.0)]
            .iter()
            .enumerate()
        {
            let base = 184 + slot * 144;
            pkt[base..base + 4].copy_from_slice(&pid.to_le_bytes());
            let bits: u64 = (1u64 << 63) | (1u64 << 62);
            pkt[base + 8..base + 16].copy_from_slice(&bits.to_le_bytes());
            pkt[base + 16..base + 20].copy_from_slice(&x.to_le_bytes());
            pkt[base + 20..base + 24].copy_from_slice(&y.to_le_bytes());
        }
        pkt
    }

    #[test]
    fn multi_pointer_selection() {
        // ACTION_MOVE: first yields pointer 0; by_id finds
        // the active (second) pointer by id.
        let pkt = synthetic_two_pointer_packet(2);
        let pointers = Wire::Sdk36
            .motion(&pkt, &mut Some(184), 1224., 2720.)
            .unwrap();
        let m0 = pointers.first();
        assert_eq!((m0.pointer_id, m0.x, m0.y), (7, 100.0, 360.0));
        let m1 = pointers.by_id(9).expect("pointer by id");
        assert_eq!((m1.pointer_id, m1.x, m1.y), (9, 250.0, 380.0));
        assert!(pointers.by_id(42).is_none());
        // ACTION_POINTER_UP (6) with pointer index 1 in bits 8..15.
        let pkt_up = synthetic_two_pointer_packet(6 | (1 << 8));
        let lift = Wire::Sdk36
            .motion(&pkt_up, &mut Some(184), 1224., 2720.)
            .unwrap()
            .at(1)
            .expect("lifted pointer");
        assert_eq!(lift.action_masked, 6);
        assert_eq!(lift.action_pointer_index, 1);
        assert_eq!(lift.pointer_id, 9);
    }

    #[test]
    fn rejects_nonfinite_coords() {
        let mut pkt = synthetic_two_pointer_packet(2);
        pkt[184 + 16..184 + 20].copy_from_slice(&f32::NAN.to_le_bytes());
        assert!(parse_motion(&pkt).is_none());
    }

    #[test]
    fn aosp_pointer_base_168() {
        // Synthetic reconstruction of the OPPO ColorOS 16.0.5 packet shape.
        let base = pointer_base_for_layout(0);
        assert_eq!(base, 168);
        assert_eq!(pointer_base_for_layout(1), 184);
        let mut pkt = vec![0u8; 312];
        pkt[0..4].copy_from_slice(&TYPE_MOTION.to_le_bytes());
        pkt[4..8].copy_from_slice(&1u32.to_le_bytes());
        pkt[28..32].copy_from_slice(&0x1002u32.to_le_bytes());
        pkt[104..108].copy_from_slice(&1f32.to_le_bytes());
        pkt[116..120].copy_from_slice(&1f32.to_le_bytes());
        pkt[12..16].copy_from_slice(&1u32.to_le_bytes());
        pkt[68..72].copy_from_slice(&0i32.to_le_bytes()); // ACTION_DOWN
        for (i, v) in [1.0f32, 0.0, 0.0, 1.0, 0.0, 0.0].iter().enumerate() {
            pkt[144 + i * 4..148 + i * 4].copy_from_slice(&v.to_le_bytes());
        }
        pkt[base..base + 4].copy_from_slice(&0i32.to_le_bytes());
        let bits: u64 = 0xf000_0000_0000_0000;
        pkt[base + 8..base + 16].copy_from_slice(&bits.to_le_bytes());
        pkt[base + 16..base + 20].copy_from_slice(&200.0f32.to_le_bytes());
        pkt[base + 20..base + 24].copy_from_slice(&356.0f32.to_le_bytes());
        let batch = Wire::Sdk36
            .motion(&pkt, &mut Some(base), 720., 1570.)
            .expect("aosp parse");
        let m = batch.first();
        assert_eq!(m.action_masked, 0);
        assert!((m.x - 200.0).abs() < 0.01 && (m.y - 356.0).abs() < 0.01);
        let p = batch.by_id(0).expect("aosp pointer");
        assert!((p.x - 200.0).abs() < 0.01 && (p.y - 356.0).abs() < 0.01);
        assert_eq!(detect_pointer_base(&pkt, 720.0, 1570.0), Some(168));
        assert_eq!(
            detect_pointer_base(
                include_bytes!("../tests/fixtures/motion_down.bin"),
                1224.0,
                2720.0
            ),
            Some(184)
        );
    }
}
