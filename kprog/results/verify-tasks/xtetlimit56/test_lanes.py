import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

W = Path('/var/tmp/kprog-worktrees/kprog-xtetlimit56')
sys.path.insert(0, str(W/'kprog/x86/micro-prog'))
spec = importlib.util.spec_from_file_location('generator', W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py')
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)
F = (1 << 64) - 1
R = 'X86_RBP'
def ins(pc, op, args, reads=(), writes=()):
    return m.NativeInsn(pc, op+' '+','.join(args), op, args,
        effects=m.NativeEffects(tuple(reads), tuple(writes), 0, 0))
hot = ins(1, 'or', ('bpl','al'), ((R,255),('X86_RAX',255)), ((R,255),))
kill = ins(3, 'mov', ('ebp','0'), (), ((R,F),))
wide = ins(4, 'test', ('ebp','ebp'), ((R,0xffffffff),))
low = ins(2, 'test', ('bpl','bpl'), ((R,255),))
def selected(body, edges):
    return m.dead_upper_byte_lanes(body, set(edges), {((),1):SimpleNamespace()}, 99)
assert 1 in selected([hot,low,kill,wide], [(1,2),(2,3),(3,4),(4,99)])
assert 1 not in selected([hot,low,kill,wide], [(1,2),(2,3),(2,4),(3,99),(4,99)])
assert 1 not in selected([hot,low], [(1,2)])
assert 1 not in selected([hot,low], [(1,66)])
high = ins(1,'or',('bpl','bh'),((R,255),('X86_RBX',65280)),((R,255),))
assert 1 not in selected([high,kill],[(1,3),(3,99)])
missing = m.replace(low,effects=None)
assert 1 not in selected([hot,missing,kill],[(1,2),(2,3),(3,99)])
returned = ins(1,'or',('al','bl'),(('X86_RAX',255),('X86_RBX',255)),(('X86_RAX',255),))
assert 1 not in selected([returned],[(1,99)])
# Independent byte semantics: both old-word encodings produce equal live low
# bits and logical flags for every pair of byte inputs and several upper words.
for op in ('and','or','xor'):
    for upper in (0,0x18600,0x80000000,0x123456789abcde00):
        for a in range(256):
            for b in range(256):
                v = (a & b) if op=='and' else (a | b) if op=='or' else (a ^ b)
                old = (upper | a) & ~255 | v
                new = v
                assert old & 255 == new
                assert (old & 255 == 0, bool(old & 128), (old & 255).bit_count()%2) == (new == 0, bool(new & 128), new.bit_count()%2)
print('7 CFG cases and 786432 byte/flag equivalence cases passed')
