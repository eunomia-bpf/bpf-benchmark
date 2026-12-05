import sys,json,importlib.util
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-arange85')
spec=importlib.util.spec_from_file_location('ts',root/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
key='arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR'
records={key:dict(post='post-3JT6pR',B='/workspaces/kprog-raw/arange82/gen/'+key+'/trusted_arm64.bpf.o')}
for r in records.values():
 if r['post']!='post-3JT6pR':continue
 directory=Path(r['B']).parent
 a=json.loads((directory/'artifacts.json').read_text());g=json.loads((directory/'gen.json').read_text())
 functions,rodata=ts.gen.parse_native_linked_program(ts.gen.Bench('trusted_arm64',g['entry'],'raw'),directory)
 functions=ts.arm64_section_map_relocations(functions,directory/'trusted_arm64.proof.o',a['maps'],isa=ts.gen)


 insns=functions['generic_kprobe_process_event']
 rows=[]
 for i in insns:
  if 0xb34<=i.addr<=0xbc8:
   writes=(i.operands and i.operands[0] in ('w24','x24','w21','x21') and i.mnemonic not in ('cmp','tst','str','strb','strh','stp'))
   if writes or i.mnemonic in ('bl','cmp','b.ls','b.hi') or any(r in ('w24','x24','w21','x21') for r in i.operands):
    rows.append({'P':hex(i.addr),'instruction':i.raw,'writes_count_operand':bool(writes)})
 Path('/workspaces/kprog-raw/arange85/count-definition-evidence.json').write_text(json.dumps({'interval':['0xb34','0xbc8'],'observations':rows},indent=2)+'\n')
 for row in rows:print(row)
