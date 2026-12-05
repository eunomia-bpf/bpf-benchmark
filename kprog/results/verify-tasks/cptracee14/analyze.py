import importlib.util,json,sys,os,subprocess
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-cptracee14');sys.path[:0]=[str(w/'kprog'),str(w/'kprog/x86/micro-prog')]
if os.environ.get('BASELINE'):
 import x86_abi
 exec(compile(subprocess.check_output(['git','show','HEAD^:kprog/x86/micro-prog/x86_abi.py']),str(w/'kprog/x86/micro-prog/x86_abi.py'),'exec'),x86_abi.__dict__)
spec=importlib.util.spec_from_file_location('tracegen',w/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');g=importlib.util.module_from_spec(spec);sys.modules[spec.name]=g;spec.loader.exec_module(g)
r=Path('/workspaces/kprog-raw/cptracee14')/('baseline-analysis' if os.environ.get('BASELINE') else 'candidate-analysis');r.mkdir(exist_ok=True)
p=next(Path('/var/tmp/kprog-tmp/cptracee12/x86').glob('**/generated/trusted_x86.proof.o'))
insns,functions,end,rodata=g.parse_native_linked_program('trusted_x86',p.parent)
events={}
def profile(frame,event,arg):
 if event!='call' or frame.f_code.co_name!='push' or not frame.f_code.co_filename.endswith('/x86_abi.py'):return
 parent=frame.f_back.f_locals; before=parent.get('incoming'); after=frame.f_locals.get('state'); insn=parent.get('insn')
 if before is None or after is None or insn is None:return
 a,b=before.pointers.get(-56,False),after.pointers.get(-56,False)
 if type(a).__name__=='EntryPointer' and repr(a)!=repr(b):
  regs=(*dict.fromkeys(v[0] for v in g.REGS.values()),'X86_XMM0')
  events[insn.addr]=dict(P=hex(insn.addr),native=insn.raw,before=repr(a),after=repr(b),registers={r:dict(alias=repr(before.aliases[i]),constant=before.constants[i],tags=before.tags[i]) for i,r in enumerate(regs) if r in ['X86_RDI','X86_RSI','X86_RDX','X86_RCX','X86_R8','X86_R12']})
original=g.check_definedness
records=[]
all_states={}
edges=set()
def checked(*args,**kwargs):
 kwargs['cfg_edges']=edges
 result=original(*args,**kwargs);all_states.update(kwargs['incoming_states']);regs=(*dict.fromkeys(v[0] for v in g.REGS.values()),'X86_XMM0')
 for (context,pc),s in kwargs['incoming_states'].items():
  if pc in (0x465,0x702,0xdb1,0x441e):
   rsp=s.aliases[regs.index('X86_RSP')]
   records.append(dict(P=hex(pc),context=repr(context),rsp=repr(rsp),rbx=repr(s.aliases[regs.index('X86_RBX')]),pointers={str(k):repr(v) for k,v in s.pointers.items()},native=next(i.raw for i in args[0] if i.addr==pc)))
 return result
g.check_definedness=checked
sys.setprofile(profile)
rendered=g.render_program('trusted_x86',insns,functions,kind='raw',exit_addr=end,rodata16=rodata,program_section='raw_tracepoint/sched_process_exec',trusted_map_bindings=[])
sys.setprofile(None)
(r/'typed-reloads.json').write_text(json.dumps([l.strip() for l in rendered.splitlines() if 'WRITE_REG_PTR_TAG' in l and 'ctx,' in l],indent=2)+'\n')
(r/'alias-invalidations.json').write_text(json.dumps(list(events.values()),indent=2)+'\n')
(r/'source-provenance.json').write_text(json.dumps(records,indent=2)+'\n')
for row in events.values():print(json.dumps(row))

parents={}
for a,b in edges:parents.setdefault(b,set()).add(a)
by_pc={i.addr:i for i in insns}
regs=(*dict.fromkeys(v[0] for v in g.REGS.values()),'X86_XMM0')
reach=[]
for pc,reg in [(0xdc1,'X86_R12'),(0x4270,'X86_RDI'),(0x427e,'X86_RDI'),(0x4285,'X86_RDI')]:
 todo=list(parents.get(pc,()));seen=set();definitions=[]
 while todo:
  a=todo.pop()
  if a in seen:continue
  seen.add(a);i=by_pc[a];dst=g.reg_info(i.operands[0]) if i.operands else None
  if dst and dst[0]==reg and i.mnemonic not in {'test','cmp','push'}:
   incoming=[v for (c,at),v in all_states.items() if at==a]
   definitions.append(dict(P=hex(a),native=i.raw,aliases=[{r:repr(v.aliases[n]) for n,r in enumerate(regs) if r in ['X86_RAX','X86_R14','X86_R12','X86_RDI']} for v in incoming]))
  else:todo.extend(parents.get(a,()))
 reach.append(dict(load=hex(pc),register=reg,definitions=definitions))
(r/'reaching-definitions.json').write_text(json.dumps(reach,indent=2)+'\n')
for x in reach:print(json.dumps(x))
