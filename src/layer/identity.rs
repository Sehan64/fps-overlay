// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Android 11 SurfaceFlinger --proto (LayersProto). Never infer task identity
//! from display names: --latency later uses the exact name as a lookup key.
use std::collections::BTreeSet;

pub(super) const MAX_BYTES: usize = 4 << 20;
const MAX_LAYERS: usize = 4096;
const MAX_DEPTH: usize = 128;
const BAD: &str = "malformed SurfaceFlinger layer snapshot";
type Result<T> = std::result::Result<T, &'static str>;

#[derive(Debug, Clone, PartialEq, Eq)]
pub(super) struct Layer {
    pub(super) id: i32,
    pub(super) name: String,
    task: i32,
    uid: i32,
    window_type: i32,
    ancestors: Vec<i32>,
}

// Only decode the wire types used by layers.proto. All lengths are slices
// of the bounded dump, and nesting follows the schema, not the input.
fn varint(bytes: &mut &[u8]) -> Result<u64> {
    let mut value = 0;
    for shift in (0..64).step_by(7) {
        let (&byte, rest) = bytes.split_first().ok_or(BAD)?;
        *bytes = rest;
        if (shift == 63 && byte > 1) || (shift != 0 && byte == 0) {
            return Err(BAD);
        }
        value |= u64::from(byte & 127) << shift;
        if byte < 128 {
            return Ok(value);
        }
    }
    Err(BAD)
}

enum Value<'a> {
    Int(u64),
    Bytes(&'a [u8]),
    Float,
}

impl<'a> Value<'a> {
    fn int(self) -> Result<i32> {
        match self {
            Self::Int(n) => i32::try_from(n as i64).map_err(|_| BAD),
            _ => Err(BAD),
        }
    }
    fn boolean(self) -> Result<bool> {
        match self {
            Self::Int(n @ 0..=1) => Ok(n == 1),
            _ => Err(BAD),
        }
    }
    fn bytes(self) -> Result<&'a [u8]> {
        match self {
            Self::Bytes(b) => Ok(b),
            _ => Err(BAD),
        }
    }
    fn text(self) -> Result<&'a str> {
        std::str::from_utf8(self.bytes()?).map_err(|_| BAD)
    }
}

fn fields<'a>(
    mut bytes: &'a [u8],
    repeated: &[u64],
    mut read: impl FnMut(u64, Value<'a>) -> Result<()>,
) -> Result<()> {
    let mut seen = 0u64;
    while !bytes.is_empty() {
        let tag = varint(&mut bytes)?;
        let key = tag >> 3;
        if !(1..64).contains(&key) || (seen & (1 << key) != 0 && !repeated.contains(&key)) {
            return Err(BAD);
        }
        seen |= 1 << key;
        let value = match tag & 7 {
            0 => Value::Int(varint(&mut bytes)?),
            2 => {
                let len = usize::try_from(varint(&mut bytes)?).map_err(|_| BAD)?;
                let (data, rest) = bytes.split_at_checked(len).ok_or(BAD)?;
                bytes = rest;
                Value::Bytes(data)
            }
            5 => {
                bytes = bytes.get(4..).ok_or(BAD)?;
                Value::Float
            }
            _ => return Err(BAD),
        };
        read(key, value)?;
    }
    Ok(())
}

// Both RectProto and ActiveBufferProto contain four 32-bit integer fields.
fn dimensions(bytes: &[u8]) -> Result<[i32; 4]> {
    let mut sides = [0; 4];
    fields(bytes, &[], |key, value| {
        *sides.get_mut((key - 1) as usize).ok_or(BAD)? = value.int()?;
        Ok(())
    })?;
    Ok(sides)
}

#[derive(Default)]
struct Node<'a> {
    id: i32,
    parent: i32,
    children: &'a [u8],
    name: &'a str,
    kind: &'a str,
    primary: bool,
    hidden: bool,
    visible: bool,
    buffered: bool,
    focused: Option<i32>,
    uid: Option<i32>,
    window_type: Option<i32>,
    task: Option<i32>,
}

impl<'a> Node<'a> {
    fn metadata(&mut self, bytes: &[u8]) -> Result<()> {
        let (mut key, mut data) = (0, &[][..]);
        fields(bytes, &[], |k, v| {
            match k {
                1 => key = v.int()?,
                2 => data = v.bytes()?,
                _ => return Err(BAD),
            }
            Ok(())
        })?;
        let slot = match key {
            1 => &mut self.uid,
            2 => &mut self.window_type,
            3 => &mut self.task,
            _ => return Ok(()),
        };
        // LayerMetadata stores the little-endian Parcel int32, not a varint.
        let n = i32::from_le_bytes(data.try_into().map_err(|_| BAD)?);
        if slot.replace(n).is_some() {
            return Err(BAD);
        }
        Ok(())
    }

    fn input(&mut self, bytes: &[u8]) -> Result<()> {
        let (mut kind, mut visible, mut focused) = (0, false, false);
        fields(bytes, &[], |k, v| {
            match k {
                2 => kind = v.int()?,
                6 => visible = v.boolean()?,
                8 => focused = v.boolean()?,
                1 | 5 | 13 if matches!(v, Value::Int(_)) => (),
                3 | 4 | 15 if matches!(v, Value::Bytes(_)) => (),
                7 | 9 | 14 => {
                    v.boolean()?;
                }
                10..=12 if matches!(v, Value::Float) => (),
                _ => return Err(BAD),
            }
            Ok(())
        })?;
        if focused {
            if !visible {
                return Err("focused window invisible");
            }
            self.focused = Some(kind);
        }
        Ok(())
    }

    fn parse(bytes: &'a [u8]) -> Result<Self> {
        // proto3 omits zero values, including primary layer stack 0.
        let mut n = Node {
            primary: true,
            ..Node::default()
        };
        fields(bytes, &[38, 42], |k, v| {
            match k {
                1 => n.id = v.int()?,
                2 => n.name = v.text()?,
                3 => n.children = v.bytes()?, // packed int32
                5 => n.kind = v.text()?,
                7 => fields(v.bytes()?, &[2], |k, v| {
                    let [l, t, r, b] = dimensions(v.bytes()?)?;
                    if k != 2 || r <= l || b <= t {
                        return Err(BAD);
                    }
                    n.visible = true;
                    Ok(())
                })?,
                9 => n.primary = v.int()? == 0,
                22 => n.hidden = v.int()? & 1 != 0,
                25 => n.parent = v.int()?,
                27 => {
                    let [width, height, _, _] = dimensions(v.bytes()?)?;
                    if width <= 0 || height <= 0 {
                        return Err(BAD);
                    }
                    n.buffered = true;
                }
                42 => n.metadata(v.bytes()?)?,
                47 => n.input(v.bytes()?)?,
                // Check unused fields against the API 30 wire types; their
                // contents (position, frame number, etc.) are not identity.
                4 | 6 | 8 | 11..=15 | 18..=21 | 23 | 24 | 30 | 31 | 38 | 39 | 43..=46 | 48 | 50
                    if matches!(v, Value::Bytes(_)) =>
                {
                    ()
                }
                10 | 26 | 28 | 32..=35 | 37 | 40 | 52 if matches!(v, Value::Int(_)) => (),
                16 | 17 | 29 | 36 | 51 => {
                    v.boolean()?;
                }
                41 | 49 if matches!(v, Value::Float) => (),
                _ => return Err(BAD),
            }
            Ok(())
        })?;
        if n.id <= 0 || n.name.is_empty() || n.name.len() > 4096 || n.kind.is_empty() {
            return Err(BAD);
        }
        Ok(n)
    }

    fn identify(&self, task: i32, parents: &[Node]) -> Result<Layer> {
        // InputMonitor sends focus to the client root. With BLAST the root
        // is a child of the container carrying WMS's owner and window type.
        let window = match self.kind {
            "BufferQueueLayer" => self,
            "BufferStateLayer" if self.uid.is_none() && self.window_type.is_none() => parents
                .last()
                .filter(|p| p.kind == "ContainerLayer")
                .ok_or("missing BLAST container")?,
            _ => return Err("unknown content surface"),
        };
        let Some(window_type @ (1 | 2)) = window.window_type else {
            return Err("not a base or application window");
        };
        let uid = window
            .uid
            .filter(|uid| (10_000..20_000).contains(&(uid % 100_000)))
            .ok_or("not an app owner")?;
        if self.focused != Some(window_type) || self.task.is_some() {
            return Err("content window not focused");
        }
        if self.name.starts_with('-')
            || self.name.chars().any(char::is_control)
            || parents.iter().chain([self]).any(|n| {
                n.hidden || n.name.starts_with("fps_overlay") || n.name.starts_with("fps_probe_")
            })
        {
            return Err("excluded layer");
        }
        Ok(Layer {
            id: self.id,
            name: self.name.to_owned(),
            task,
            uid,
            window_type,
            ancestors: parents.iter().map(|p| p.id).collect(),
        })
    }
}

pub(super) fn select(proto: &[u8], task: i32) -> Result<Layer> {
    if task <= 0 || proto.len() > MAX_BYTES {
        return Err(BAD);
    }
    let mut ids = BTreeSet::new();
    let mut names = BTreeSet::new();
    let mut parents: Vec<Node> = Vec::new();
    let mut found_task = false;
    let mut focused = false;
    let mut selected = None;

    // Layer::writeToProto writes each parent followed by all its children
    // in the order given by field 3. Check both directions, including EOF.
    fields(proto, &[1], |key, value| {
        if key != 1 || ids.len() >= MAX_LAYERS || parents.len() >= MAX_DEPTH {
            return Err(BAD);
        }
        let n = Node::parse(value.bytes()?)?;
        if !ids.insert(n.id) || !names.insert(n.name) {
            return Err("duplicate layer id or name");
        }
        if let Some(p) = parents.last_mut() {
            if n.parent != p.id || n.primary != p.primary || varint(&mut p.children)? != n.id as u64
            {
                return Err(BAD);
            }
        } else if n.parent != -1 {
            return Err(BAD);
        }

        if n.primary && n.focused.is_some() {
            if focused {
                return Err("ambiguous primary focus");
            }
            focused = true;
        }
        // An enclosing ActivityStack has its own task ID. Only the leaf
        // task may own our measurement, and not a temporary animation leash.
        let in_task = parents.iter().rev().find_map(|p| p.task) == Some(task);
        if n.task == Some(task) {
            if found_task || !n.primary || n.kind != "EffectLayer" {
                return Err("ambiguous task layer");
            }
            found_task = true;
        } else if in_task && n.task.is_some() {
            return Err("not a leaf task");
        }
        // Count all visible buffers, even SurfaceViews without window
        // metadata. A second possible content surface defeats attribution.
        if in_task && n.visible && n.buffered {
            if selected.is_some() {
                return Err("multiple visible task buffers");
            }
            selected = Some(n.identify(task, &parents)?);
        }
        if !n.children.is_empty() {
            parents.push(n);
        } else {
            while parents.last().is_some_and(|p| p.children.is_empty()) {
                parents.pop();
            }
        }
        Ok(())
    })?;
    if !parents.is_empty() {
        return Err(BAD);
    }
    selected.ok_or("no attributable foreground buffer")
}

#[cfg(test)]
pub(super) fn fixture(task: i32, id: i32) -> Vec<u8> {
    let parent = if id == 10 { 11 } else { 10 };
    tests::snapshot(task, parent, &[id], tests::app(id, parent))
}

#[cfg(test)]
mod tests {
    use super::*;
    const NAME: &str = "com.example/.Game#0";

    fn var(mut n: u64) -> Vec<u8> {
        let mut b = Vec::new();
        while n >= 128 {
            b.push(n as u8 | 128);
            n >>= 7;
        }
        b.push(n as u8);
        b
    }

    fn int(k: u64, v: i32) -> Vec<u8> {
        [var(k << 3), var(v as u64)].concat()
    }
    fn data(k: u64, v: &[u8]) -> Vec<u8> {
        [var((k << 3) | 2), var(v.len() as u64), v.to_vec()].concat()
    }
    fn metadata(key: i32, v: i32) -> Vec<u8> {
        data(42, &[int(1, key), data(2, &v.to_le_bytes())].concat())
    }
    fn node(id: i32, parent: i32, kind: &str, name: &str, children: &[i32]) -> Vec<u8> {
        let mut b = [
            int(1, id),
            data(2, name.as_bytes()),
            data(5, kind.as_bytes()),
            int(25, parent),
        ]
        .concat();
        if !children.is_empty() {
            b.extend(data(
                3,
                &children
                    .iter()
                    .flat_map(|&c| var(c as u64))
                    .collect::<Vec<_>>(),
            ));
        }
        b
    }
    fn visible() -> Vec<u8> {
        data(7, &data(2, &[int(3, 800), int(4, 600)].concat()))
    }
    fn buffer() -> Vec<u8> {
        data(27, &[int(1, 800), int(2, 600)].concat())
    }
    fn input(kind: i32) -> Vec<u8> {
        data(47, &[int(2, kind), int(6, 1), int(8, 1)].concat())
    }
    pub(super) fn app(id: i32, parent: i32) -> Vec<u8> {
        [
            node(id, parent, "BufferQueueLayer", NAME, &[]),
            visible(),
            buffer(),
            input(1),
            metadata(1, 10147),
            metadata(2, 1),
        ]
        .concat()
    }
    pub(super) fn snapshot(task: i32, parent: i32, children: &[i32], content: Vec<u8>) -> Vec<u8> {
        let root = [
            node(parent, -1, "EffectLayer", "Task=42#0", children),
            metadata(3, task),
        ]
        .concat();
        [data(1, &root), data(1, &content)].concat()
    }

    #[test]
    fn exact_name_is_not_identity() {
        let first = select(&fixture(42, 201), 42).unwrap();
        assert_eq!(first.name, NAME);
        assert!(select(&fixture(43, 201), 42).is_err());
        assert_ne!(first, select(&fixture(42, 202), 42).unwrap());
        assert_ne!(
            first,
            select(&snapshot(42, 19, &[201], app(201, 19)), 42).unwrap()
        );
        let later = snapshot(42, 10, &[201], [app(201, 10), int(37, 300)].concat());
        assert_eq!(first, select(&later, 42).unwrap());
    }

    #[test]
    fn blast_focus_is_on_child_below_leaf_task() {
        let stack = [node(1, -1, "EffectLayer", "Stack#0", &[2]), metadata(3, 11)].concat();
        let task = [node(2, 1, "EffectLayer", "Task#0", &[3]), metadata(3, 42)].concat();
        let parent = [
            node(3, 2, "ContainerLayer", NAME, &[4]),
            metadata(1, 110147),
            metadata(2, 2),
        ]
        .concat();
        let child = [
            node(4, 3, "BufferStateLayer", "Game(BLAST)#0", &[]),
            input(2),
            visible(),
            buffer(),
        ]
        .concat();
        let proto = [stack, task, parent, child]
            .into_iter()
            .flat_map(|n| data(1, &n))
            .collect::<Vec<_>>();
        assert_eq!(select(&proto, 42).unwrap().id, 4);
        assert!(select(&proto, 11).is_err());
    }

    #[test]
    fn a_second_buffer_needs_no_window_metadata_to_be_ambiguous() {
        let mut proto = snapshot(42, 10, &[1, 2], app(1, 10));
        let other = [
            node(2, 10, "BufferQueueLayer", "SurfaceView#0", &[]),
            buffer(),
        ]
        .concat();
        assert!(select(&proto, 42).is_err()); // missing child
        let mut hidden = proto.clone();
        hidden.extend(data(1, &other));
        assert_eq!(select(&hidden, 42).unwrap().id, 1);
        proto.extend(data(1, &[other, visible()].concat()));
        assert!(select(&proto, 42).is_err());
    }

    #[test]
    fn require_unique_identity_and_primary_focus_across_entire_snapshot() {
        for extra in [
            node(8, -1, "ContainerLayer", NAME, &[]),
            node(1, -1, "ContainerLayer", "Another#0", &[]),
            [node(8, -1, "EffectLayer", "Leash#0", &[]), metadata(3, 42)].concat(),
            [node(8, -1, "BufferQueueLayer", "Dialog#0", &[]), input(2)].concat(),
        ] {
            let mut proto = fixture(42, 1);
            proto.extend(data(1, &extra));
            assert!(select(&proto, 42).is_err());
        }
        let mut proto = fixture(42, 1);
        proto.extend(data(
            1,
            &node(8, -1, "BufferQueueLayer", "fps_overlay#0", &[]),
        ));
        assert_eq!(select(&proto, 42).unwrap().id, 1);
    }

    #[test]
    fn reject_overlay_system_hidden_or_unfocused_content() {
        let with = |name: &str, uid, kind, focus, region: Vec<u8>| {
            let n = [
                node(1, 10, "BufferQueueLayer", name, &[]),
                metadata(1, uid),
                metadata(2, kind),
                input(focus),
                buffer(),
                region,
            ]
            .concat();
            select(&snapshot(42, 10, &[1], n), 42)
        };
        for name in ["fps_overlay#0", "fps_probe_22#0", "--proto", "test\0#0"] {
            assert!(with(name, 10147, 1, 1, visible()).is_err());
        }
        assert!(with(NAME, 2000, 1, 1, visible()).is_err());
        assert!(with(NAME, 10147, 2038, 2038, visible()).is_err());
        assert!(with(NAME, 10147, 1, 2, visible()).is_err());
        assert!(with(NAME, 10147, 1, 1, vec![]).is_err());
        for extra in [int(9, 1), int(22, 1), metadata(1, 2000), input(2)] {
            assert!(select(&snapshot(42, 10, &[1], [app(1, 10), extra].concat()), 42).is_err());
        }
    }

    #[test]
    fn reject_damage_and_unbounded_or_inconsistent_trees() {
        let proto = fixture(42, 1);
        for end in 0..proto.len() {
            assert!(select(&proto[..end], 42).is_err());
        }
        for extra in [
            vec![10, 128, 0],
            vec![10, 255],
            vec![255; 11],
            vec![0; MAX_BYTES],
        ] {
            assert!(select(&[proto.clone(), extra].concat(), 42).is_err());
        }
        assert!(select(&snapshot(42, 10, &[2], app(1, 10)), 42).is_err());
        assert!(select(&snapshot(42, 10, &[1], app(1, 9)), 42).is_err());
        assert!(select(&snapshot(42, 10, &[1], app(1, 1)), 42).is_err());
        let mut deep = proto.clone();
        for id in 100..=100 + MAX_DEPTH as i32 {
            let parent = if id == 100 { -1 } else { id - 1 };
            let children = if id == 100 + MAX_DEPTH as i32 {
                vec![]
            } else {
                vec![id + 1]
            };
            deep.extend(data(
                1,
                &node(
                    id,
                    parent,
                    "ContainerLayer",
                    &format!("level#{id}"),
                    &children,
                ),
            ));
        }
        assert!(select(&deep, 42).is_err());
        let mut wide = proto;
        for id in 100..100 + MAX_LAYERS as i32 {
            wide.extend(data(
                1,
                &node(id, -1, "ContainerLayer", &format!("root#{id}"), &[]),
            ));
        }
        assert!(select(&wide, 42).is_err());
    }
}
