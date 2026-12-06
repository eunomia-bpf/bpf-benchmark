"""Map a retained static-checker refusal and inspect its native copy relation.

Usage: analyze.py SOURCE_TREE RAW_OUT
SOURCE_TREE supplies the named candidate's compiler source.
This diagnostic generates and loads no bytecode.
"""
import gzip
import hashlib
import importlib.util
import json
import struct
import subprocess
import sys
from pathlib import Path

from elftools.elf.elffile import ELFFile

source, out = map(Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=True)
old = Path('/workspaces/kprog-raw/copyhelper176')
request = 'x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'
obj = old / 'gen' / request / 'trusted_x86.bpf.o'
log = old / 'loads' / ('loads-post-fg2gAp') / (request + '.log.gz')
candidate = '96fd2cd83d60486ddfb3422b9625ece231351250'
sys.path[:0] = [str(source/'kprog'), str(source/'kprog/x86/micro-prog')]
spec = importlib.util.spec_from_file_location('tail_isa', source/'kprog/x86/micro-prog/generate_micro_sim_proofs.py')
isa = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = isa
spec.loader.exec_module(isa)
from verifier_shaping import (x86_stack_reload_bounds, x86_strided_copy_loops,
                              x86_residual_copy_indices, x86_bounded_pair_reloads,
                              x86_byte_copy_pairs)

main, functions, end, _ = isa.parse_native_linked_program('trusted_x86', obj.parent)
by = {i.addr: i for i in main}
states, edges, disjoint, memory = {}, set(), set(), {}
isa.check_definedness([*main, *(i for body in functions.values() for i in body)], {}, end,
    isa, packet_abi=False, incoming_states=states, cfg_edges=edges)
reload_bounds = x86_stack_reload_bounds(main, states, isa=isa, subfunctions=functions.values(),
    count_disjoint=disjoint, scalar_memory=memory)
copies = x86_strided_copy_loops(main, reload_bounds, isa=isa)
residual = x86_residual_copy_indices(main, copies, disjoint, isa=isa)
pair = x86_bounded_pair_reloads(main, states, memory, isa=isa)[0x10b0]
byte = x86_byte_copy_pairs(main, isa=isa)[0x1252]

from verifier_shaping import x86_seven_copy_loops, x86_copy_endpoint_transport
loops=x86_seven_copy_loops(main,isa=isa)

evidence=[]
facts=x86_copy_endpoint_transport(main,{0x10b0:pair},isa=isa,evidence=evidence)
from verifier_shaping import x86_byte_copy_pairs
dwords=x86_byte_copy_pairs(main,isa=isa,width=32)
for pc,body in dwords.items():
 if 0x10b0<pc<0x14b0:
  pass
(out/'native-copy.json').write_text(json.dumps([dict(pc=i.addr,mnemonic=i.mnemonic,operands=i.operands) for i in main if 0x1210<=i.addr<=0x1238],indent=2)+'\n')
print('transport targets', [hex(k) for k in facts])

(out/'transport-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')

(out/"native-region.json").write_text(json.dumps([dict(pc=i.addr,mnemonic=i.mnemonic,operands=i.operands) for i in main if 0x10b0<=i.addr<=0x1260],indent=2)+"\n")
