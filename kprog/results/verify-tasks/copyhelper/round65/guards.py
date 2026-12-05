import sys,json
from pathlib import Path
from dataclasses import replace
from types import SimpleNamespace
root=Path('/var/tmp/kprog-worktrees/kprog-copyhelper65');sys.path.insert(0,str(root/'kprog/x86'));import trusted_specializer as t
old=Path('/workspaces/kprog-raw/copyhelper62/gen-x86/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp')
ins,fn,exit,ro=t.gen.parse_native_linked_program('trusted_x86',old)
original=t.gen.x86_stack_reload_bounds; rows=[]
def capture(body,states,**kw):
 result=original(body,states,**kw)
 if not any(i.addr==0x4762 for i in body):return result
 regs=list(dict.fromkeys(r[0] for r in t.gen.REGS.values()));ri=regs.index('X86_RDI')
 fixture={}
 for key,st in states.items():
  tags=list(st.tags)
  if key[1]==0x4758:tags[ri]&=~(1<<4)
  fixture[key]=SimpleNamespace(tags=tags,aliases=st.aliases,constants=st.constants)
 cases=[('retained-native',body,states,None),('disjoint-map-store',body,fixture,4095)]
 for name,operand,want in [('overlapping-store','QWORD PTR [rsp+0x20]',None),('partial-overlap','QWORD PTR [rsp+0x1c]',None),('disjoint-stack-store','QWORD PTR [rsp+0x30]',4095)]:
  modified=[replace(i,operands=(operand,i.operands[1])) if i.addr==0x4758 else i for i in body]
  cases.append((name,modified,fixture,want))
 for name,b,s,want in cases:
  got=original(b,s,**kw).get(0x4762);assert got==want,(name,got,want);rows.append(dict(case=name,target_mask=got,passed=True))
 return result
t.gen.x86_stack_reload_bounds=capture
meta=json.loads(Path('/workspaces/repository/corpus/results/x86_kvm_corpus_20261201_164031_677736/details/shim-logs/kprog-verdicts/post-fg2gAp/metadata.json').read_text())
args=dict(kind='raw',exit_addr=exit,rodata16=ro,program_section='kprobe/generic_retkprobe_event',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in meta['maps']])
text=t.gen.render_program('trusted_x86',ins,fn,**args)
t.gen.x86_stack_reload_bounds=lambda *a,**kw:{}
baseline=t.gen.render_program('trusted_x86',ins,fn,**args)
assert text==baseline,'candidate changed generated C'
rows.append(dict(case='same-generated-source',passed=True))
Path('/workspaces/kprog-raw/copyhelper65/guards.json').write_text(json.dumps(rows,indent=2))
print('guard cases',len(rows),'passed; target remains unchanged')
