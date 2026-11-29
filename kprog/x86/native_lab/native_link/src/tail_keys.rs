use std::collections::VecDeque;

use crate::{LookupKind, LookupSiteSpec};

pub type KeyRange = (u32, u32);

#[derive(Default)]
pub struct KeyStep {
    pub writes: Vec<usize>,
    pub copy: Option<(usize, usize)>,
    pub value: Option<(usize, u32)>,
    pub insert: Option<(usize, u32, u32)>,
    pub successors: Vec<usize>,
    pub unknown_jump: bool,
}

// Only constant assignments and register copies introduce knowledge. Joins
// include every incoming value; an unknown predecessor destroys the range.
pub fn key_facts(steps: &[KeyStep]) -> Vec<Option<[Option<KeyRange>; 32]>> {
    let mut incoming = vec![None; steps.len()];
    if steps.is_empty() { return incoming; }
    incoming[0] = Some([None; 32]);
    let mut queue = VecDeque::from([0]);
    while let Some(index) = queue.pop_front() {
        let step = &steps[index];
        let before = incoming[index].unwrap();
        let mut after = before;
        for &reg in &step.writes { after[reg] = None; }
        if let Some((dst, src)) = step.copy { after[dst] = before[src]; }
        if let Some((dst, value)) = step.value { after[dst] = Some((value, value)); }
        if let Some((dst, mask, value)) = step.insert {
            after[dst] = before[dst].filter(|(lo, hi)| lo == hi)
                .map(|(old, _)| { let v = (old & !mask) | value; (v, v) });
        }
        if step.unknown_jump { after = [None; 32]; }
        for &target in &step.successors {
            let merged = match incoming[target] {
                None => after,
                Some(old) => std::array::from_fn(|reg| match (old[reg], after[reg]) {
                    (Some(a), Some(b)) => Some((a.0.min(b.0), a.1.max(b.1))),
                    _ => None,
                }),
            };
            if incoming[target] != Some(merged) {
                incoming[target] = Some(merged);
                queue.push_back(target);
            }
        }
    }
    incoming
}

pub fn tail_bounds(map: Option<&LookupSiteSpec>, key: Option<KeyRange>) -> Option<bool> {
    let map = map.filter(|map| matches!(map.kind, LookupKind::ProgArray))?;
    let (lo, hi) = key?;
    if hi < map.max_entries { Some(true) }
    else if lo >= map.max_entries { Some(false) }
    else { None }
}
