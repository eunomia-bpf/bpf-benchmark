"""Read retained request instructions and checker states without generating or loading B."""
import gzip
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

REPO = Path(sys.argv[1])
RAW = Path('/workspaces/kprog-raw/cptracee14')
OUT = Path('/workspaces/kprog-raw/cptracee18')
PROGRAM = 'x86_kvm_corpus_20261201_143829_608812-post-3EJcuD'
OBJECT = RAW / 'gen-active' / PROGRAM / 'trusted_x86.bpf.o'
LOG = RAW / 'load-x86' / (PROGRAM + '.log.gz')
OUT.mkdir(parents=True, exist_ok=True)
sys.path[:0] = [str(REPO / 'kprog'), str(REPO / 'kprog/x86/micro-prog')]
spec = importlib.util.spec_from_file_location(
    'trace_interval', REPO / 'kprog/x86/micro-prog/generate_micro_sim_proofs.py')
isa = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = isa
spec.loader.exec_module(isa)
from verifier_shaping import x86_countdown_branches, x86_loop_length_bound

native, functions, _, _ = isa.parse_native_linked_program('trusted_x86', OBJECT.parent)
insns = sorted(native + [i for body in functions.values() for i in body], key=lambda i: i.addr)
index = next(n for n, i in enumerate(insns) if i.addr == 0x468e)
source_bound = x86_loop_length_bound(insns, isa=isa)(index, 'X86_R8')
branches = x86_countdown_branches(insns, isa=isa)

assert source_bound == 4095
assert '== 0' in branches[0x4676]
assert 'X86_SIM_L_TRUNC32' in branches[0x468e] and '& 4095U' in branches[0x468e]
assert '& 4095U' in branches[0x4692]
assert '(__u32)__x86_copy_bound' in branches[0x4692]
assert any('& 4095U' in text and '>=' in text for text in branches.values())
for value in range(1, source_bound + 1):
    assert ((value - 1) & 4095) == value - 1
limit = insns[index]
guard = next(i for i in insns if i.addr == 0x4676)
from dataclasses import replace
for address, change in [(0x412b, dict(mnemonic='or')), (guard.addr, dict(mnemonic='jne'))]:
    other = [replace(i, **change) if i.addr == address else i for i in insns]
    output = x86_countdown_branches(other, isa=isa)
    assert not any('__x86_copy_request_468e' in text for text in output.values())
(OUT/'count-check.json').write_text(json.dumps(dict(request='post-3EJcuD', request_bound=source_bound, count_mask=4095, arithmetic_identities=4095, negative_cases=2, guard_unchanged=True),indent=2)+'\n')
print('count identity: 4095 values; missing mask/nonzero guard: 2 negative cases; lowering uses: passed')
