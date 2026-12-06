"""Trace the deepest scratch spill's register definitions and demanded uses."""
import bisect
import gzip
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile

raw = Path('/workspaces/kprog-raw/xlsframe58')
data = json.loads(gzip.open(raw/'frame-definitions.json.gz', 'rt').read())
with open(data['summary']['object'], 'rb') as f:
    ins = list(struct.iter_unpack('<BBhi', ELFFile(f).get_section_by_name('kprobe/trusted').data()))
def effect(i):
    op, regs, off, imm = ins[i]
    dst, src, cls = regs & 15, regs >> 4, op & 7
    if cls == 0:
        return set(), {dst}
    if cls == 1:
        return {src}, {dst}
    if cls == 2:
        return {dst}, set()
    if cls == 3:
        return {dst, src, *([0] if op & 0xe0 == 0xc0 else [])}, set()
    if cls in [4, 7]:
        return ({dst} if op & 0xf0 != 0xb0 else set()) | ({src} if op & 8 else set()), {dst}
    if op == 0x85:
        return set(range(1, 6)), set(range(6))
    if op == 0x95:
        return {0}, set()
    if op & 0xf0 == 0:
        return set(), set()
    return {dst} | ({src} if op & 8 else set()), set()

boundaries = {0, len(ins)}
targets = {}
for i, (op, regs, off, imm) in enumerate(ins):
    if op & 7 in [5, 6] and op not in [0x85, 0x95]:
        target = i+1+(imm if op == 0x06 else off)
        targets[i] = [target] if op & 0xf0 == 0 else [i+1, target]
        boundaries.update([i+1, target])
    if op == 0x95:
        targets[i] = []
        boundaries.add(i+1)
starts = sorted(boundaries)
ends = {a: b for a, b in zip(starts, starts[1:])}
succ = {a: targets.get(b-1, [b] if b < len(ins) else []) for a, b in ends.items()}
pred = {a: [] for a in ends}
for a, ts in succ.items():
    for t in ts:
        assert t in pred
        pred[t].append(a)
def block(i):
    return starts[bisect.bisect_right(starts, i)-1]
def search(start, backwards):
    work, seen, hits = [start], set(), []
    while work:
        i = work.pop()
        if i in seen:
            continue
        seen.add(i)
        b = block(i)
        indexes = range(i, b-1, -1) if backwards else range(i, ends[b])
        found = False
        for j in indexes:
            # A wide immediate's continuation is not an instruction.
            if ins[j][0] == 0:
                continue
            used, defined = effect(j)
            if backwards:
                if 0 in defined:
                    hits.append(dict(instruction=j, instruction_fields=ins[j], kind='definition'))
                    found = True
                    break
            elif 0 in used or 0 in defined:
                hits.append(dict(instruction=j, instruction_fields=ins[j], kind='use' if 0 in used else 'overwrite'))
                found = True
                break
        if not found:
            work.extend([ends[p]-1 for p in pred[b]] if backwards else succ[b])
    return dict(blocks_visited=len(seen), hits=sorted(hits, key=lambda r:r['instruction']))
slot = next(s for s in data['functions'][1]['slots'] if s['offset'] == -464)
assert len(slot['stores']) == len(slot['loads']) == 5
rows = []
for st, ld in zip(slot['stores'], slot['loads']):
    i, j = st['instruction'], ld
    assert ins[i][:3] == (0x7b, 0x0a, -464) and ins[j][:3] == (0x79, 0xa0, -464)
    rows.append(dict(store=i, load=j, same_block=block(i)==block(j),
                     reaching_register0_definitions=search(i-1, True),
                     next_register0_uses=search(j+1, False)))
result = dict(request='post-LSEu4v', offset=-464, rows=rows,
              dead_save_pairs=sum(not any(h['kind']=='use' for h in r['next_register0_uses']['hits']) for r in rows),
              proposed_frame_without_deepest=448, proposed_rounded_chain_without_deepest=480,
              rewrite_applied=False, proof_status='Definition/use inventory; root stability and stack alias proofs remain open.')
(raw/'deepest-trace.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(dict(dead_save_pairs=result['dead_save_pairs'], pairs=[dict(store=r['store'], load=r['load'], same_block=r['same_block'],
                 definitions=len(r['reaching_register0_definitions']['hits']), uses=sum(h['kind']=='use' for h in r['next_register0_uses']['hits'])) for r in rows])))
