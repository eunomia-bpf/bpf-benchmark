import sys,json,importlib.util
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-arange112')
spec=importlib.util.spec_from_file_location('ts',root/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
key='arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR'
records={key:dict(post='post-3JT6pR',B='/workspaces/kprog-raw/arange110/gen/'+key+'/trusted_arm64.bpf.o')}
for r in records.values():
 if r['post']!='post-3JT6pR':continue
 directory=Path(r['B']).parent
 a=json.loads((directory/'artifacts.json').read_text());g=json.loads((directory/'gen.json').read_text())
 functions,rodata=ts.gen.parse_native_linked_program(ts.gen.Bench('trusted_arm64',g['entry'],'raw'),directory)
 functions=ts.arm64_section_map_relocations(functions,directory/'trusted_arm64.proof.o',a['maps'],isa=ts.gen)


 insns=functions['generic_kprobe_process_event']

from collections import defaultdict
encoded=defaultdict(list)
for i in insns:
 try:
  e=ts.gen.encode(i,{}, {})
 except Exception:continue
 line=f'ARM64_SIM_RUN_KNOWN_OP3({e.op}, {e.dst}, {e.src}, {e.src2}, {e.src3}, {e.width}, {e.aux}, {e.imm});'
 encoded[line].append(dict(P=hex(i.addr),mnemonic=i.mnemonic,operands=list(i.operands)))
Path('/workspaces/kprog-raw/arange112/native-source-map.json').write_text(json.dumps(encoded,indent=2)+'\n')
print('encoded native instruction forms',len(encoded))
