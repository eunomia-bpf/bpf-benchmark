import importlib.util
import json
import sys
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path('/workspaces/kprog-raw/xtetlimit56')
W = Path('/var/tmp/kprog-worktrees/kprog-xtetlimit56')
sys.path.insert(0, str(W / 'kprog/x86/micro-prog'))
spec = importlib.util.spec_from_file_location('generator', W / 'kprog/x86/micro-prog/generate_micro_sim_proofs.py')
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)
G = Path('/workspaces/kprog-raw/xtetlimit49/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
main, functions, end, ro = m.parse_proof_object_program('trusted_x86', G)
insns = main + [i for body in functions.values() for i in body]
states, edges = {}, set()
m.check_definedness(insns, {}, end, m, incoming_states=states, cfg_edges=edges, packet_abi=False)
by_pc = {i.addr:i for i in insns}
succ = defaultdict(set)
for a,b in edges:
    succ[a].add(b)

def trace(start, initial_mask=((1 << 64) - 1) ^ 255):
    pending = deque((child, initial_mask, [start, child]) for child in succ[start])
    seen, reads, kills, exits = {}, [], [], []
    while pending:
        pc, mask, path = pending.popleft()
        old = seen.get(pc, 0)
        if mask & ~old == 0:
            continue
        seen[pc] = old | mask
        if pc == end:
            exits.append(dict(P=hex(pc), mask=hex(mask)))
            continue
        i = by_pc[pc]
        if i.effects is None:
            raise ValueError(f'No image-bound effects: {pc:x}')
        use = dict(i.effects.reads).get('X86_RBP', 0) & mask
        kill = dict(i.effects.writes).get('X86_RBP', 0) & mask
        if use:
            reads.append(dict(P=hex(pc), op=i.mnemonic, args=i.operands, mask=hex(use), path=[hex(x) for x in path]))
            # The first observation proves these bits live on this path.
            mask &= ~use
        if kill:
            kills.append(dict(P=hex(pc), op=i.mnemonic, args=i.operands, mask=hex(kill), path=[hex(x) for x in path]))
            mask &= ~kill
        if mask:
            if not succ[pc]:
                exits.append(dict(P=hex(pc), op=i.mnemonic, mask=hex(mask)))
            pending.extend((child, mask, path+[child]) for child in succ[pc])
    return dict(start=hex(start), initial_mask=hex(initial_mask), visited=len(seen), first_reads=reads, kills=kills, exits=exits)

result = dict(instructions=len(insns), states=len(states), edges=len(edges),
              traces=[trace(x) for x in [0x1d25,0x1d29]],
              low_byte_traces=[trace(x,255) for x in [0x1d25,0x1d29]])
(ROOT/'rbp-byte-liveness.json').write_text(json.dumps(result, indent=2)+'\n')
for t in result['traces']:
    print(t['start'], 'visited',t['visited'],'reads',len(t['first_reads']),'kills',len(t['kills']),'exits',len(t['exits']))
    for r in t['first_reads'][:6]:
        print(r['P'],r['op'],r['args'],r['mask'])
