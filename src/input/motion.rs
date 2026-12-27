// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Raw touchscreen coordinates for the default display. Only the two
//! existing SDK 36.0 bases may be distinguished by packet length.
use super::{word, Wire, TYPE_MOTION};

const MAX_POINTERS: usize = 16;
const POINTER_BASE_TRANSSION: usize = 184;
const POINTER_BASE_AOSP: usize = 168;
const TOUCHSCREEN: u32 = 0x1002;

pub const fn pointer_base_for_layout(window_info_layout: i32) -> usize {
    if window_info_layout == 0 {
        POINTER_BASE_AOSP
    } else {
        POINTER_BASE_TRANSSION
    }
}

pub fn starts_gesture(pkt: &[u8]) -> bool {
    word(pkt, 68) == Some(0)
}

#[derive(Debug, Default, Clone, Copy, PartialEq)]
pub struct Motion {
    pub action_masked: i32,
    pub pointer_id: i32,
    pub action_pointer_index: i32,
    pub x: f32,
    pub y: f32,
}

/// Keep validated samples on the stack. A bad secondary pointer invalidates
/// the entire event before any gesture or channel state is changed.
pub struct MotionBatch {
    pointers: [Motion; MAX_POINTERS],
    count: usize,
}

impl MotionBatch {
    pub fn first(&self) -> Motion {
        self.pointers[0]
    }
    pub fn at(&self, index: usize) -> Option<Motion> {
        self.pointers[..self.count].get(index).copied()
    }
    pub fn by_id(&self, id: i32) -> Option<Motion> {
        self.pointers[..self.count]
            .iter()
            .find(|m| m.pointer_id == id)
            .copied()
    }
}

pub(super) struct Layout {
    base: usize,
    count: usize,
    stride: usize,
}

impl Wire {
    pub(super) fn motion_layout(self, pkt: &[u8]) -> Option<Layout> {
        let (count_offset, fixed, stride) = match self {
            #[cfg(test)]
            Self::Sdk30 => (136, 144, 136),
            #[cfg(test)]
            Self::Sdk31 { .. } => (152, 160, 136),
            #[cfg(test)]
            Self::Sdk32 { .. } => (156, 160, 136),
            #[cfg(test)]
            Self::Sdk33 => (12, 168, 136),
            _ => (12, POINTER_BASE_AOSP, 144),
        };
        let count = word(pkt, count_offset)? as usize;
        if !(1..=MAX_POINTERS).contains(&count) {
            return None;
        }
        let base = pkt.len().checked_sub(count * stride)?;
        if base != fixed && !(self == Self::Sdk36 && base == POINTER_BASE_TRANSSION) {
            return None;
        }
        // Sanitized 31 and 32 messages are the same size. In particular a
        // nonzero count at +156 is not valid padding on 31.
        #[cfg(test)]
        match self {
            Self::Sdk30 if word(pkt, 140)? != 0 => return None,
            Self::Sdk31 { .. } if word(pkt, 156)? != 0 => return None,
            Self::Sdk31 { .. } | Self::Sdk32 { .. } if word(pkt, 12)? != 0 => return None,
            _ => {}
        }
        Some(Layout {
            base,
            count,
            stride,
        })
    }

    pub fn motion(
        self,
        pkt: &[u8],
        pinned: &mut Option<usize>,
        disp_w: f32,
        disp_h: f32,
    ) -> Option<MotionBatch> {
        if word(pkt, 0)? != TYPE_MOTION
            || self.sequence(pkt)? == 0
            || word(pkt, 28)? != TOUCHSCREEN
            || word(pkt, 32)? != 0
        {
            return None;
        }
        let Layout {
            base,
            count,
            stride,
        } = self.motion_layout(pkt)?;
        if pinned.is_some_and(|expected| expected != base) {
            return None;
        }
        let action = word(pkt, 68)?;
        let index = (action >> 8) as usize;
        match action & 0xff {
            5 | 6 if count >= 2 && index < count => {}
            0 | 1 if count == 1 && index == 0 => {}
            2..=4 | 7..=12 if index == 0 => {}
            _ => return None,
        }
        let (window, raw) = self.transforms(pkt)?;
        let mut batch = MotionBatch {
            pointers: [Motion::default(); MAX_POINTERS],
            count,
        };
        let mut seen = 0_u32;
        for (slot, ptr) in batch
            .pointers
            .iter_mut()
            .zip(pkt[base..].chunks_exact(stride))
        {
            let id = word(ptr, 0)?;
            if id >= 32 || seen & (1 << id) != 0 {
                return None;
            }
            seen |= 1 << id;
            let (px, py) = axes(ptr)?;
            window.apply(px, py)?;
            let (x, y) = raw.apply(px, py)?;
            // Screen bounds are a plausibility check for layout detection
            // only. A pinned channel can outlive the old display dimensions.
            if pinned.is_none() && (!in_range(x, disp_w) || !in_range(y, disp_h)) {
                return None;
            }
            *slot = Motion {
                action_masked: (action & 0xff) as i32,
                action_pointer_index: index as i32,
                pointer_id: id as i32,
                x,
                y,
            };
        }
        *pinned = Some(base);
        Some(batch)
    }

    fn transforms(self, pkt: &[u8]) -> Option<(Transform, Transform)> {
        #[cfg(test)]
        if self == Self::Sdk30 {
            // Scale and offset apply only to local coordinates. Raw values
            // are already in logical display space.
            let window = Transform([
                float(pkt, 104)?,
                0.,
                0.,
                float(pkt, 108)?,
                float(pkt, 112)?,
                float(pkt, 116)?,
            ]);
            precision_and_cursor(pkt, 120)?;
            return Some((window.checked()?, Transform::IDENTITY));
        }
        let window = Transform::read(pkt, 104)?;
        precision_and_cursor(pkt, 128)?;
        let raw = match self {
            #[cfg(test)]
            Self::Sdk31 { rotated } => {
                let flags = window.rotation()?;
                legacy_rotation(pkt, 144, flags, rotated)?
            }
            #[cfg(test)]
            Self::Sdk32 { rotated } => legacy_rotation(pkt, 148, word(pkt, 144)?, rotated)?,
            _ => Transform::read(pkt, 144)?,
        };
        Some((window, raw))
    }
}

fn in_range(value: f32, extent: f32) -> bool {
    extent.is_finite() && extent > 0. && (-500.0..=extent + 500.).contains(&value)
}

fn float(pkt: &[u8], at: usize) -> Option<f32> {
    Some(f32::from_bits(word(pkt, at)?))
}

fn precision_and_cursor(pkt: &[u8], at: usize) -> Option<()> {
    let precision = [float(pkt, at)?, float(pkt, at + 4)?];
    let cursor = [float(pkt, at + 8)?, float(pkt, at + 12)?];
    // Android uses NaN as an absent cursor on touchscreen packets.
    (precision.iter().all(|v| v.is_finite() && *v >= 0.)
        && (cursor.iter().all(|v| v.is_finite()) || cursor.iter().all(|v| v.is_nan())))
    .then_some(())
}

fn axes(ptr: &[u8]) -> Option<(f32, f32)> {
    // BitSet64 is MSB first. With both X/Y required they are always the
    // first two packed floats. Validate only populated axes; the rest is slack.
    let bits = u64::from_le_bytes(ptr.get(8..16)?.try_into().ok()?);
    let count = bits.count_ones() as usize;
    if bits >> 62 != 3 || count > 30 || ptr.get(136).is_some_and(|&resampled| resampled > 1) {
        return None;
    }
    for axis in 0..count {
        if !float(ptr, 16 + 4 * axis)?.is_finite() {
            return None;
        }
    }
    Some((float(ptr, 16)?, float(ptr, 20)?))
}

struct Transform([f32; 6]);

impl Transform {
    fn read(pkt: &[u8], at: usize) -> Option<Self> {
        let mut m = [0.; 6];
        for (i, elem) in m.iter_mut().enumerate() {
            *elem = float(pkt, at + i * 4)?;
        }
        Self(m).checked()
    }

    fn checked(self) -> Option<Self> {
        let [a, b, c, d, _, _] = self.0;
        let det = a * d - b * c;
        (self.0.iter().all(|v| v.is_finite()) && det.is_finite() && det != 0.).then_some(self)
    }

    fn apply(&self, x: f32, y: f32) -> Option<(f32, f32)> {
        let [a, b, c, d, tx, ty] = self.0;
        let point = (a * x + b * y + tx, c * x + d * y + ty);
        (point.0.is_finite() && point.1.is_finite()).then_some(point)
    }

    #[cfg(test)]
    const IDENTITY: Self = Self([1., 0., 0., 1., 0., 0.]);

    /// SDK 31 derives the ui::Transform rotation from the window, ignoring
    /// its translation and scale. Reject shears and mirrored projections.
    #[cfg(test)]
    fn rotation(&self) -> Option<u32> {
        let [a, b, c, d, _, _] = self.0;
        match (a, b, c, d) {
            (_, 0., 0., _) if a > 0. && d > 0. => Some(0),
            (0., _, _, 0.) if b < 0. && c > 0. => Some(4),
            (_, 0., 0., _) if a < 0. && d < 0. => Some(3),
            (0., _, _, 0.) if b > 0. && c < 0. => Some(7),
            _ => None,
        }
    }
}

/// SDK 31/32 per-window rotation is an explicit property of the profile,
/// never inferred by choosing whichever interpretation looks in bounds.
#[cfg(test)]
fn legacy_rotation(pkt: &[u8], at: usize, flags: u32, rotated: bool) -> Option<Transform> {
    let w = word(pkt, at)? as i32;
    let h = word(pkt, at + 4)? as i32;
    // Unset display dimensions (both zero) are the WindowInfo defaults.
    // They are not used when per-window rotation is disabled.
    if (w <= 0 || h <= 0) && (rotated || w != 0 || h != 0) {
        return None;
    }
    let matrix = match flags {
        0 => Transform::IDENTITY,
        4 => Transform([0., -1., 1., 0., h as f32, 0.]),
        3 => Transform([-1., 0., 0., -1., w as f32, h as f32]),
        7 => Transform([0., 1., -1., 0., 0., w as f32]),
        _ => return None,
    };
    Some(if rotated { matrix } else { Transform::IDENTITY })
}
