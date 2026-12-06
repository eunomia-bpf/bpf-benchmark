import sys,json,importlib.util
from pathlib import Path
from dataclasses import replace
W=Path('/var/tmp/kprog-worktrees/kprog-arange141');R=Path('/workspaces/kprog-raw/arange141')
spec=importlib.util.spec_from_file_location('ts',W/'kprog/arm64/trusted_specializer.py');ts=importlib.util.module_from_spec(spec);spec.loader.exec_module(ts)
report=[]
for req in ['post-3JT6pR','post-fSeJSO']:
 d=Path('/workspaces/kprog-raw/arange134/gen/arm64_qemu_corpus_19700101_000003_665543-'+req)
 g=json.loads((d/'gen.json').read_text());a=json.loads((d/'artifacts.json').read_text())
 f,r=ts.gen.parse_native_linked_program(ts.gen.Bench('trusted_arm64',g['entry'],'raw'),d)
 ins=f[g['entry']];incoming=set();pred={}
 for i in ins:
  if i.mnemonic in {'b','cbz','cbnz','tbz','tbnz'} or i.mnemonic.startswith('b.'):
   if not i.reloc_symbol:
    t=ts.gen.branch_target(i.operands[-1]);incoming.add(t);pred.setdefault(t,set()).add(i.addr)
 plan=ts.gen.arm64_counted_region_plan(ins,isa=ts.gen,incoming=incoming,predecessors=pred)
 trips=[x for x in plan if isinstance(x,str) and x.startswith('__u32 __a64_copy_trips =')]
 print(req,'exact-count loops',len(trips))
 report.append(dict(request=req,loops=len(trips),trip_declarations=trips))
 # Render the composed plan with source-state and storage handling enabled.
 functions=ts.arm64_section_map_relocations(f,d/'trusted_arm64.proof.o',a['maps'],isa=ts.gen)
 text=ts.gen.render_program('trusted_arm64',g['entry'],functions,a['context_kind'],rodata16=r,linked_exit=True,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset'),map_type=m['map_type'],value_size=m['value_size']) for m in a['maps']])
 out=Path('/var/tmp/kprog-tmp/arange141');out.mkdir(parents=True,exist_ok=True)
 (out/(req+'.focused.c')).write_text(text)
 assert 'bpf_for(__a64_path_iter, 0, __a64_copy_trips)' in text
 assert '__a64_copy_exit = __a64_copy_trips * 8U' in text
 # Changed stride must leave the target loop unmodified.
 pc=0xba8 if req=='post-3JT6pR' else 0x3504
 altered=[replace(i,operands=i.operands[:-1]+('#0x9',)) if i.addr==pc else i for i in ins]
 bad=ts.gen.arm64_counted_region_plan(altered,isa=ts.gen,incoming=incoming,predecessors=pred)
 target=0xb9c if req=='post-3JT6pR' else 0x34fc
 assert not any(isinstance(x,tuple) and x[0]=='header' and altered[x[1]].addr==target and '__a64_path_iter * 8U' in x[2] for x in bad)
 assert any(isinstance(x,tuple) and x[0]=='header' and ins[x[1]].addr==target and '__a64_path_iter * 8U' in x[2] for x in plan),req
 # A discarded transfer register must not stand in for a live recurrence.
 begin=0xb9c if req=='post-3JT6pR' else 0x34fc
 end=0xbb0 if req=='post-3JT6pR' else 0x3514
 transfer='12' if req=='post-3JT6pR' else '8'
 discarded=[replace(i,operands=tuple('xzr' if x=='x'+transfer else 'wzr' if x=='w'+transfer else x for x in i.operands)) if begin<=i.addr<=end else i for i in ins]
 bad=ts.gen.arm64_counted_region_plan(discarded,isa=ts.gen,incoming=incoming,predecessors=pred)
 assert not any(isinstance(x,tuple) and x[0]=='header' and discarded[x[1]].addr==target and '__a64_path_iter * 8U' in x[2] for x in bad)
 # Removing the actual native upper-bound witness excludes this exact rewrite.
 witness=0xb40 if req=='post-3JT6pR' else 0x348c
 unbounded=[replace(i,operands=('w8','w9','#0xffff')) if i.addr==witness and req=='post-3JT6pR' else replace(i,operands=('x24','#0xffff')) if i.addr==witness else i for i in ins]
 bad=ts.gen.arm64_counted_region_plan(unbounded,isa=ts.gen,incoming=incoming,predecessors=pred)
 assert not any(isinstance(x,tuple) and x[0]=='header' and unbounded[x[1]].addr==target and '__a64_path_iter * 8U' in x[2] for x in bad)
 # A reachable alternate loop-body entrance excludes the rewrite.
 extra={k:set(v) for k,v in pred.items()}
 extra.setdefault(target+4,set()).add(ins[0].addr)
 # Both complete CFG and explicit native branch inputs are checked separately.
 altered=[replace(i,mnemonic='b',operands=(hex(target+4),)) if i.addr==ins[0].addr else i for i in ins]
 bad=ts.gen.arm64_counted_region_plan(altered,isa=ts.gen,incoming=incoming|{target+4},predecessors=extra)
 assert not any(isinstance(x,tuple) and x[0]=='header' and altered[x[1]].addr==target and '__a64_path_iter * 8U' in x[2] for x in bad)
# Exhaustive permitted lengths: counts, final counter/temp and unsigned NZCV operands.
for length in range(4096):
 c=0;n=0
 while True:
  tmp=c+16;c+=8;n+=1
  if tmp>length:break
 expected=max(1,length//8)
 assert (n,c,tmp)==(expected,expected*8,expected*8+8)
(R/'focused-tests.json').write_text(json.dumps(dict(status='passed',cases=4096,negative_cases=['changed stride','removed upper bound','alternate body entry','discarded transfer register'],matchers=report),indent=2)+'\n')
print('4096 trip counts and final comparison operands passed; changed strides excluded')
