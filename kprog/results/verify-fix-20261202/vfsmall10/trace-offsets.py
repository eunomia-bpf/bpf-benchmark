from pathlib import Path
import sys,fcntl,inspect,json,collections,subprocess,hashlib
root=Path('/workspaces/repository');out=Path('/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall10')
with open('/workspaces/.agent-state/kprog-lanes/locks/generator','a') as lock:
 fcntl.flock(lock,fcntl.LOCK_SH)
 sys.path.insert(0,str(root/'kprog/x86'))
 import trusted_specializer as ts
 g=ts.gen; original=g.check_definedness;sites={};counts=collections.Counter();summary={}
 class Observed(set):
  def add(self,value):
   super().add(value)
   if value is not None:return
   caller=inspect.currentframe().f_back;line=caller.f_lineno;f=caller
   while f is not None and 'insn' not in f.f_locals:f=f.f_back
   assert f is not None
   v=f.f_locals;insn=v['insn'];key=f'{line}:{insn.addr:x}'
   counts[line]+=1
   r=dict(line=line,pc=hex(insn.addr),native=insn.raw,rsp_alias=str(v['alias'][v['rsp']]),rsp_tags=v['incoming'].tags[v['rsp']])
   operand=caller.f_locals.get('operand')
   if operand is None and v['args'] and g.is_mem(v['args'][0]):operand=v['args'][0]
   if operand is not None:
    base,ix,scale,disp=g.parse_mem_terms(operand)
    r['address_registers']={reg:dict(alias=str(v['incoming'].aliases[v['index'][reg]]),tags=v['incoming'].tags[v['index'][reg]]) for reg in [base,ix] if reg!='X86_REG_NONE'}
   sites[key]=r
 def traced(*args,**kwargs):
  target=kwargs['stack_value_offsets'];offsets=Observed();kwargs['stack_value_offsets']=offsets
  extent=original(*args,**kwargs);target.update(offsets)
  summary.update(stack_bytes=extent,offsets=sorted(n for n in offsets if n is not None),unknown=None in offsets)
  return extent
 g.check_definedness=traced
 directory=Path('/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall8/gen/x86_kvm_corpus_20261201_143829_608812-post-MtIuQx')
 insns,functions,end,rodata=g.parse_native_linked_program('trusted_x86',directory)
 source=g.render_program('trusted_x86',insns,functions,kind='raw',exit_addr=end,rodata16=rodata,program_section='kretprobe')
 summary.update(source_parent=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),proof_sha256=hashlib.sha256((directory/'trusted_x86.proof.o').read_bytes()).hexdigest(),unknown_additions_by_line=dict(counts),unknown_sites=list(sites.values()),declaration=next(l for l in source.splitlines() if l.startswith('#define X86_SIM_STACK_VALUE_WORDS')))
 (out/'offset-origin.json').write_text(json.dumps(summary,indent=2)+'\n')
 print('stack_bytes',summary['stack_bytes'],'unknown additions',dict(counts),'sites',len(sites),flush=True)
 for r in list(sites.values())[:8]:print(r,flush=True)
