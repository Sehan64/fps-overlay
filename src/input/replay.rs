// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Synthetic profiles derived from the pinned InputTransport.h declarations.
//! These are layout regressions, not device captures or qualification.
use super::{Frame, PendingAcks, Wire};

const SEQ: u32 = 0x7654_3210;
const XY_AND_SIZE: u64 = 0xd000_0000_0000_0000;
const IDENTITY: [f32; 6] = [1., 0., 0., 1., 0., 0.];

fn put(b: &mut [u8], offset: usize, n: u32) {
    b[offset..offset + 4].copy_from_slice(&n.to_le_bytes());
}

fn matrix(b: &mut [u8], offset: usize, m: [f32; 6]) {
    for (i, v) in m.into_iter().enumerate() {
        put(b, offset + 4 * i, v.to_bits());
    }
}

fn packet(wire: Wire, kind: u32, size: usize) -> Vec<u8> {
    let mut b = vec![0; size];
    put(&mut b, 0, kind);
    let seq_at = if wire == Wire::Sdk30 { 8 } else { 4 };
    put(&mut b, seq_at, SEQ);
    put(&mut b, seq_at + 4, 0x1234); // eventId != seq
    b
}

// (size with one pointer, size with sixteen pointers, count offset)
fn layout(wire: Wire) -> (usize, usize, usize) {
    match wire {
        Wire::Sdk30 => (280, 2320, 136),
        Wire::Sdk31 { .. } => (296, 2336, 152),
        Wire::Sdk32 { .. } => (296, 2336, 156),
        Wire::Sdk33 => (304, 2344, 12),
        _ => (312, 2472, 12),
    }
}

fn motion(wire: Wire, action: u32, count: usize) -> Vec<u8> {
    let (one, sixteen, count_at) = layout(wire);
    let stride = (sixteen - one) / 15;
    let mut b = packet(wire, 1, one + stride * (count - 1));
    put(&mut b, count_at, count as u32);
    put(&mut b, 28, 0x1002);
    put(&mut b, 68, action);
    matrix(&mut b, 104, [0.5, 0., 0., 0.5, -20., -60.]);
    match wire {
        Wire::Sdk30 => matrix(&mut b, 104, [0.5, 0.5, -20., -60., 1., 1.]),
        Wire::Sdk31 { .. } => {
            put(&mut b, 144, 600);
            put(&mut b, 148, 800);
        }
        Wire::Sdk32 { .. } => {
            put(&mut b, 148, 600);
            put(&mut b, 152, 800);
        }
        _ => matrix(&mut b, 144, IDENTITY),
    }
    for (i, ptr) in b[one - stride..].chunks_exact_mut(stride).enumerate() {
        put(ptr, 0, 31 - i as u32);
        ptr[8..16].copy_from_slice(&XY_AND_SIZE.to_le_bytes());
        put(ptr, 16, (120. + i as f32).to_bits());
        put(ptr, 20, 200f32.to_bits());
        put(ptr, 24, 1f32.to_bits());
        put(ptr, 28, f32::NAN.to_bits()); // unused capacity is not a reported axis
        if stride == 144 {
            ptr[136] = 1;
        }
    }
    b
}

#[test]
fn dispatch_and_consumer_message_contracts() {
    for wire in Wire::all() {
        let sizes = match wire {
            Wire::Sdk30 => [104, 24, 0, 0, 0],
            Wire::Sdk31 { .. } | Wire::Sdk32 { .. } => [104, 16, 16, 24, 0],
            Wire::Sdk37Qpr2 => [104, 20, 16, 32, 16],
            _ => [104, 16, 16, 24, 16],
        };
        for (kind, size) in [0, 3, 4, 5, 7].into_iter().zip(sizes) {
            for len in [16, 20, 24, 32, 103, 104, 105, 4096] {
                let b = packet(wire, kind, len);
                let expected = if len == size {
                    Frame::Other(SEQ)
                } else {
                    Frame::Invalid(Some(SEQ))
                };
                assert_eq!(wire.frame(&b), expected, "{wire:?} kind={kind} len={len}");
            }
        }
        assert_eq!(wire.frame(&packet(wire, 99, 32)), Frame::Invalid(Some(SEQ)));
        assert_eq!(wire.frame(&packet(wire, 2, 24)), Frame::Invalid(None));
        assert_eq!(wire.frame(&[0; 104]), Frame::Invalid(None));
        let mut b = [0; 32];
        b[0] = 6;
        b[16] = 10;
        b[24] = 11;
        let expected = if wire == Wire::Sdk30 {
            Frame::Invalid(None)
        } else {
            Frame::Timeline
        };
        assert_eq!(wire.frame(&b), expected);
        assert_eq!(wire.frame(&b[..31]), Frame::Invalid(None));
        b[4] = 1;
        assert_eq!(wire.frame(&b), Frame::Invalid(None));
        b[4] = 0;
        b[24] = 9;
        assert_eq!(wire.frame(&b), Frame::Invalid(None));
    }
}

#[test]
fn motion_lengths_counts_and_actions() {
    for wire in Wire::all() {
        let (one, sixteen, count_at) = layout(wire);
        let mut b = motion(wire, 0, 1);
        assert_eq!(b.len(), one);
        for end in 0..one {
            assert!(!matches!(wire.frame(&b[..end]), Frame::Motion(_)));
            assert!(wire.motion(&b[..end], &mut None, 600., 800.).is_none());
        }
        assert_eq!(wire.frame(&b), Frame::Motion(SEQ));
        for action in [0, 2, 3, 1] {
            put(&mut b, 68, action);
            let p = wire.motion(&b, &mut None, 600., 800.).unwrap().first();
            assert_eq!(
                (p.action_masked, p.pointer_id, p.x, p.y),
                (action as i32, 31, 120., 200.)
            );
        }
        b.push(0);
        assert_eq!(wire.frame(&b), Frame::Invalid(Some(SEQ)));
        let mut b = motion(wire, 0xf06, 16);
        assert_eq!(b.len(), sixteen);
        let p = wire.motion(&b, &mut None, 600., 800.).unwrap();
        let last = p.at(p.first().action_pointer_index as usize).unwrap();
        assert_eq!(last.pointer_id, 16);
        assert_eq!(p.by_id(16), Some(last));
        assert_eq!(last.x, 135.);
        for action in [0x1006, 0x102, 0, 1, 0x1_0005, u32::MAX] {
            put(&mut b, 68, action);
            assert!(wire.motion(&b, &mut None, 600., 800.).is_none());
        }
        for count in [0, 15, 17, u32::MAX] {
            put(&mut b, count_at, count);
            assert_eq!(wire.frame(&b), Frame::Invalid(Some(SEQ)));
        }
    }
}

#[test]
fn raw_rotations_follow_the_selected_wire() {
    let profiles = Wire::all()
        .into_iter()
        .chain([Wire::Sdk31 { rotated: true }, Wire::Sdk32 { rotated: true }]);
    for wire in profiles {
        for (flags, transform, rotated_xy) in [
            (0, IDENTITY, (120., 200.)),
            (4, [0., -1., 1., 0., 800., 0.], (600., 120.)),
            (3, [-1., 0., 0., -1., 600., 800.], (480., 600.)),
            (7, [0., 1., -1., 0., 0., 600.], (200., 480.)),
        ] {
            let mut b = motion(wire, 0, 1);
            let rotated = match wire {
                Wire::Sdk30 => false,
                Wire::Sdk31 { rotated } => {
                    let [a, b1, c, d, _, _] = transform;
                    matrix(&mut b, 104, [a * 2., b1 * 2., c * 2., d * 2., 25., -3.]);
                    rotated
                }
                Wire::Sdk32 { rotated } => {
                    put(&mut b, 144, flags);
                    rotated
                }
                _ => {
                    matrix(&mut b, 144, transform);
                    true
                }
            };
            let p = wire.motion(&b, &mut None, 800., 800.).unwrap().first();
            let expected = if rotated { rotated_xy } else { (120., 200.) };
            assert_eq!((p.x, p.y), expected, "{wire:?} flags={flags}");
        }
    }
}

#[test]
fn malformed_secondary_pointer_cannot_pin_a_layout() {
    for wire in Wire::all() {
        let valid = motion(wire, 0x105, 2);
        let (second, _, _) = layout(wire);
        for (at, bad) in [
            (28, 0x2002),
            (32, 1),
            (104, 0),
            (104, f32::NAN.to_bits()),
            (second, 31),
            (second, 32),
            (second + 12, 0x8000_0000),
            (second + 12, u32::MAX),
            (second + 16, f32::INFINITY.to_bits()),
            (second + 24, f32::NAN.to_bits()),
        ] {
            let mut broken = valid.clone();
            put(&mut broken, at, bad);
            let mut pinned = None;
            assert!(
                wire.motion(&broken, &mut pinned, 600., 800.).is_none(),
                "{wire:?} at={at}"
            );
            assert_eq!(pinned, None);
            wire.motion(&valid, &mut pinned, 600., 800.).unwrap();
            assert!(wire.motion(&broken, &mut pinned, 600., 800.).is_none());
        }
    }
}

#[test]
fn do_not_guess_the_wire_or_change_bases_mid_gesture() {
    let a = Wire::Sdk31 { rotated: false };
    let b = Wire::Sdk32 { rotated: false };
    for (wire, other) in [(a, b), (b, a)] {
        assert_eq!(wire.frame(&motion(other, 0, 1)), Frame::Invalid(Some(SEQ)));
    }
    let mut bad = motion(b, 2, 1);
    put(&mut bad, 144, 1); // unsupported reflection
    assert!(b.motion(&bad, &mut None, 600., 800.).is_none());
    for (direct, rotated, offset) in [
        (a, Wire::Sdk31 { rotated: true }, 144),
        (b, Wire::Sdk32 { rotated: true }, 148),
    ] {
        let mut unset = motion(direct, 0, 1);
        unset[offset..offset + 8].fill(0);
        assert!(direct.motion(&unset, &mut None, 600., 800.).is_some());
        assert!(rotated.motion(&unset, &mut None, 600., 800.).is_none());
    }
    let raw = include_bytes!("../../tests/fixtures/motion_down.bin");
    for wire in Wire::all() {
        if wire != Wire::Sdk36 {
            assert!(wire.motion(raw, &mut None, 1224., 2720.).is_none());
        }
    }
    let wire = Wire::Sdk36;
    let mut pinned = None;
    wire.motion(raw, &mut pinned, 1224., 2720.).unwrap();
    assert!(wire
        .motion(&motion(wire, 2, 1), &mut pinned, 1224., 2720.)
        .is_none());
    let mut old_display = raw.to_vec();
    put(&mut old_display, 68, 2);
    put(&mut old_display, 200, 2200f32.to_bits());
    assert!(wire.motion(&old_display, &mut None, 1224., 2720.).is_none());
    assert!(wire
        .motion(&old_display, &mut pinned, 1224., 2720.)
        .is_some());
}

#[test]
fn both_finished_formats_survive_short_writes() {
    for wire in Wire::all() {
        let mut queue = PendingAcks::default();
        assert!(queue.push(wire, 0, true, 99).is_err());
        queue.push(wire, SEQ, true, 99).unwrap();
        assert!(queue.flush_with(|bytes| Ok(bytes.len() - 1)).is_err());
        queue
            .flush_with(|bytes| {
                let mut expected = vec![0; if wire == Wire::Sdk30 { 16 } else { 24 }];
                put(&mut expected, 0, 2);
                if wire == Wire::Sdk30 {
                    put(&mut expected, 8, SEQ);
                    put(&mut expected, 12, 1);
                } else {
                    put(&mut expected, 4, SEQ);
                    expected[8] = 1;
                    expected[16] = 99;
                }
                assert_eq!(bytes, expected);
                Ok(bytes.len())
            })
            .unwrap();
        assert!(queue.is_empty());
    }
}
