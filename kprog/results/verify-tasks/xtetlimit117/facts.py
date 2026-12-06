import importlib.util,json,sys
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit117'); R=Path('/workspaces/kprog-raw/xtetlimit117');d=Path('/workspaces/kprog-raw/xtetlimit114/gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX')
spec=importlib.util.spec_from_file_location('adapter',W/'kprog/x86/trusted_specializer.py');a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
ins,funcs,end,ro=a.gen.parse_native_linked_program('trusted_x86',d);art=json.loads((d/'artifacts.json').read_text());states={}
old=a.gen.boolean_result_fold
def capture(ii,ss,*args,**kw):
 states.update(ss);fact=old(ii,ss,*args,**kw)
 if fact:(R/('fold-'+str(kw.get('unrolled',False))+'.json')).write_text(json.dumps(fact,indent=2)+'\n')
 return fact
a.gen.boolean_result_fold=capture
text=a.gen.render_program('trusted_x86',ins,funcs,kind='raw',exit_addr=end,rodata16=ro,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in art['maps']],kernel_functions={})
regs=(*dict.fromkeys(r[0] for r in a.gen.REGS.values()),'X86_XMM0');rows=[]
for i in ins:
 if i.mnemonic!='mov' or len(i.operands)!=2:continue
 for pos,op in enumerate(i.operands):
  if not a.gen.is_mem(op):continue
  b,ix,sc,off=a.gen.parse_mem_terms(op)
  if b!='X86_RSP' or ix!='X86_REG_NONE':continue
  off=(off+(1<<63))%(1<<64)-(1<<63)
  ss=[s for (_,pc),s in states.items() if pc==i.addr]
  if not ss:continue
  origins={s.aliases[regs.index(b)] for s in ss}
  if len(origins)!=1 or type(next(iter(origins))) is not int:continue
  at=next(iter(origins))+off
  rows.append(dict(pc=hex(i.addr),op=list(i.operands),access='write' if pos==0 else 'read',width=a.gen.operand_width(op),at=at,tags=sorted({s.cell_tags.get(at,0) for s in ss}),pointers=sorted({str(s.pointers.get(at)) for s in ss}),source_tags=sorted({s.tags[regs.index(a.gen.reg_info(i.operands[1])[0])] for s in ss}) if pos==0 and a.gen.reg_info(i.operands[1]) else [],source_aliases=sorted({str(s.aliases[regs.index(a.gen.reg_info(i.operands[1])[0])]) for s in ss}) if pos==0 and a.gen.reg_info(i.operands[1]) else []))
(R/'stack-facts.json').write_text(json.dumps(rows,indent=2)+'\n')
for r in rows:
 if 0x1c00<=int(r['pc'],16)<=0x2400:print(r)
