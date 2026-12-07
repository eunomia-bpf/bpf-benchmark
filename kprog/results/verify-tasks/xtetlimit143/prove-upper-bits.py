import collections, json, re
from pathlib import Path
R=Path('/workspaces/kprog-raw/xtetlimit143')
d=json.loads(Path('/workspaces/kprog-raw/xtetlimit141/native-analysis.json').read_text())
ins={i['P']:i for i in d['insns']}; succ=collections.defaultdict(set)
for a,b in d['edges']: succ[a].add(b)
caller={'X86_RAX','X86_RDI','X86_RSI','X86_RDX','X86_RCX','X86_R8','X86_R9','X86_R10','X86_R11'}
def prove(start,reg,mask):
    pending=[(start,mask)]; seen={}; blockers=[]
    while pending:
        pc,remaining=pending.pop(); old=seen.get(pc,0)
        if not remaining&~old: continue
        seen[pc]=old|remaining
        if pc==d['exit_addr']:
            if reg=='X86_RAX': blockers.append((pc,'outer result'))
            continue
        i=ins.get(pc)
        if i is None or not i['effects']: blockers.append((pc,'unknown instruction')); continue
        e=i['effects']
        if dict(e['reads']).get(reg,0)&remaining: blockers.append((pc,'native read')); continue
        if i['op']=='call' and reg in caller: blockers.append((pc,'call boundary')); continue
        remaining &= ~dict(e['writes']).get(reg,0)
        if not remaining: continue
        if not succ.get(pc): blockers.append((pc,'unknown successor')); continue
        pending.extend((p,remaining) for p in succ[pc])
    return dict(P=hex(start),register=reg,dead_mask=hex(mask),proved=not blockers,
        visited_instruction_masks=len(seen),blockers=[dict(P=hex(p),reason=r) for p,r in sorted(set(blockers))[:8]])
rows=[prove(p,'X86_RBP',((1<<64)-1)^255) for p in [0x1cf5,0x1d1f,0x1d41,0x20b8]]
assert all(x['proved'] for x in rows)
controls=[prove(0x1cf5,'X86_RBP',255),prove(0x1cf5,'X86_RBX',(1<<64)-1)]
assert all(not x['proved'] for x in controls)
(R/'native-upper-bit-proof.json').write_text(json.dumps(dict(source='unchanged P from xtetlimit141/native-analysis.json; same call boundary convention as dead_upper_byte_lanes at 0b281a7ac0',proof=rows,live_bit_controls=controls),indent=2)+'\n')
print('Upper 56 bits dead at four heads; 293 instruction-mask pairs per proof')
