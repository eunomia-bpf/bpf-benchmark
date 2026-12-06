"""Check a native cursor equality by backward affine substitution on the CFG."""
import importlib.util,sys,json,collections
from pathlib import Path
root=Path(sys.argv[1]);obj=Path(sys.argv[2]);out=Path(sys.argv[3])
sys.path[:0]=[str(root/'kprog'),str(root/'kprog/x86/micro-prog')]
spec=importlib.util.spec_from_file_location('cursor_decode',root/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');isa=importlib.util.module_from_spec(spec);sys.modules[spec.name]=isa;spec.loader.exec_module(isa)
insns,functions,end,_=isa.parse_native_linked_program('trusted_x86',obj)
all_insns=[*insns,*(i for body in functions.values() for i in body)];by={i.addr:i for i in all_insns}
states={};edges=set();isa.check_definedness(all_insns,{},end,isa,packet_abi=True,incoming_states=states,cfg_edges=edges)
contexts=collections.defaultdict(list);parents=collections.defaultdict(set)
for (_,pc),st in states.items():contexts[pc].append(st)
for p,q in edges:parents[q].add(p)
regs=list(dict.fromkeys(r[0] for r in isa.REGS.values()));ri={r:n for n,r in enumerate(regs)}
import verifier_shaping as shaping
facts=set();shaping.x86_stack_reload_bounds(insns,states,isa=isa,subfunctions=functions.values(),count_disjoint=facts)
MOD=1<<64

def norm(e):return tuple(sorted((k,v%MOD) for k,v in e.items() if v%MOD))
def combine(a,b,m=1):
 d=dict(a)
 for k,v in b:d[k]=d.get(k,0)+m*v
 return norm(d)
def atom(k):return ((k,1),)
def location(pc,operand):
 b,i,s,o=isa.parse_mem_terms(operand);values=[]
 for st in contexts[pc]:
  if b not in ri or type(st.aliases[ri[b]]) is not int:return None
  n=st.aliases[ri[b]]+o
  if i!='X86_REG_NONE':
   if i not in ri or st.constants[ri[i]] is None:return None
   n+=st.constants[ri[i]]<<s
  values.append(n)
 return values[0] if values and len(set(values))==1 else None

def operand(pc,a):
 r=isa.reg_info(a)
 if r:
  if r[1:]!=(64,0):raise ValueError('live narrow input at '+hex(pc))
  return atom(r[0])
 if isa.is_int(a):return norm({'#':isa.parse_int(a)})
 if isa.is_mem(a):
  p=location(pc,a)
  if p is None or isa.operand_width(a)!=64:raise ValueError('unresolved memory input at '+hex(pc))
  return atom('m'+str(p))
 raise ValueError('unknown operand at '+hex(pc))

def replace(e,key,value):
 n=dict(e).get(key,0);return combine(tuple((k,v) for k,v in e if k!=key),value,n)

def call_disjoint(i,slot):
 if i.reloc_symbol=='bpf_map_lookup_elem':return True
 if i.reloc_symbol not in {'memset','memcpy','bpf_probe_read_user','bpf_probe_read_kernel','bpf_probe_read','bpf_probe_read_user_str','bpf_probe_read_kernel_str'}:return False
 size='X86_RDX' if i.reloc_symbol in {'memset','memcpy'} else 'X86_RSI'
 for st in contexts[i.addr]:
  a=st.aliases[ri['X86_RDI']];n=st.constants[ri[size]]
  if a is False and not st.tags[ri['X86_RDI']]&16:continue
  if type(a) is int and (a>=slot+8 or n is not None and 0<=n<2**32 and a+n<=slot):continue
  return False
 return bool(contexts[i.addr])

def backwards(i,e):
 if not e:return e
 a=i.operands;op=i.mnemonic;keys=dict(e)
 if op=='call':
  for k in keys:
   if k.startswith('m') and not call_disjoint(i,int(k[1:])):raise ValueError('call memory at '+hex(i.addr))
   if k in {'X86_RAX','X86_RCX','X86_RDX','X86_RSI','X86_RDI','X86_R8','X86_R9','X86_R10','X86_R11'}:raise ValueError('call register at '+hex(i.addr))
  return e
 if op in {'push','pop','rep','stos','stosb','stosq'} and any(k.startswith('m') for k in keys):raise ValueError('implicit memory write at '+hex(i.addr))
 if not a or op.startswith('j') or op in {'cmp','test','nop','ret'}:return e
 destination=isa.reg_info(a[0]);key=destination[0] if destination else None
 if isa.is_mem(a[0]) and op!='lea':
  p=location(i.addr,a[0]);width=isa.operand_width(a[0])//8
  for k in keys:
   if not k.startswith('m'):continue
   slot=int(k[1:])
   if p is not None and (p+width<=slot or p>=slot+8):continue
   if (i.addr,slot) in facts:continue
   if p==slot and width==8:key=k;break
   raise ValueError('store memory at '+hex(i.addr))
 implicit={r for r,*_ in (i.effects.writes if i.effects else ())} & set(keys)
 if key is not None:implicit.discard(key)
 if implicit:raise ValueError('implicit live register write at '+hex(i.addr))
 if key not in keys:return e
 if op in {'mov','add','sub'} and len(a)==2 and (destination is None or destination[1:]==(64,0)):
  value=operand(i.addr,a[1])
  if op=='add':value=combine(atom(key),value)
  if op=='sub':value=combine(atom(key),value,-1)
  return replace(e,key,value)
 if op=='xor' and a[0]==a[1] and destination and destination[1]>=32:return replace(e,key,())
 raise ValueError('live '+op+' at '+hex(i.addr))

def prove(target, expression, root_pc=0x22ba):
 pending=[(target,norm(expression))];seen=set();roots=0;errors=[]
 while pending:
  pc,e=pending.pop()
  if (pc,e) in seen:continue
  seen.add((pc,e))
  if len(seen)>100000:raise ValueError('proof state bound')
  if pc==root_pc:
   anchor=atom('m-264') if root_pc==0x1309 else norm({'m-264':1,'X86_RBP':1,'X86_R13':-1})
   e=replace(e,'A',anchor)
   if e:errors.append(dict(P=hex(pc),expression=e,error='root identity'))
   else:roots+=1
   continue
  if not e:continue
  if not parents[pc]:errors.append(dict(P=hex(pc),expression=e,error='unrooted entry'));continue
  for p in parents[pc]:
   try:pending.append((p,backwards(by[p],e)))
   except ValueError as error:errors.append(dict(P=hex(p),expression=e,error=str(error)))
 return dict(root=hex(root_pc),target=hex(target),proved=not errors and roots>0,states=len(seen),roots=roots,errors=errors)
targets=[(0x4287,{'X86_RBP':1,'X86_R14':1,'X86_R13':-1,'A':-1}),
 (0x4474,{'X86_R14':1,'m-264':1,'X86_R13':-1,'A':-1}),
 (0x4562,{'X86_RDI':1,'X86_R13':-1,'A':-1}),
 (0x4648,{'X86_R14':1,'m-296':1,'X86_R13':-1,'A':-1}),
 (0x472c,{'X86_RDI':1,'X86_R13':-1,'A':-1}),
 (0x47da,{'X86_R14':1,'m-264':1,'X86_R13':-1,'A':-1})]
for boundary, exits in ((0x4287,(0x429a,0x42a6)),(0x4474,(0x4487,0x4493)),(0x4648,(0x4657,0x4663)),(0x47da,(0x47e9,0x47f5))):
 expression=next(e for t,e in targets if t==boundary)
 targets.extend((t,expression) for t in exits)
report=[prove(t,e) for t,e in targets]
assert all(r['proved'] for r in report), report
from dataclasses import replace as change
mutations=[]
for pc in (0x4284,0x437c,0x446f,0x455f,0x4644,0x4729):
 old=by[pc]
 assert old.mnemonic=='add'
 by[pc]=change(old,mnemonic='sub')
 tested=[prove(t,e) for t,e in targets if t>pc]
 assert any(not r['proved'] for r in tested), hex(pc)
 mutations.append(dict(P=hex(pc),caught=sum(not r['proved'] for r in tested)))
 by[pc]=old
old=by[0x437f];by[0x437f]=change(old,operands=('r14','rsi'))
assert not prove(0x4562,dict(X86_RDI=1,X86_R13=-1,A=-1))['proved']
by[0x437f]=old
parents[0x455f].add(0x1309)
assert not prove(0x4562,dict(X86_RDI=1,X86_R13=-1,A=-1))['proved']
parents[0x455f].remove(0x1309)
print('six add/sub, one cursor-move and one alternate-entry counterexamples detected')

report += [prove(t,e,0x1309) for t,e in targets if t in (0x4562,0x472c)]
out.write_text(json.dumps(dict(identities=report,mutations=mutations),indent=2)+'\n')
for r in report:print(r['root'],'to',r['target'],'proved',r['proved'],'states',r['states'],'roots',r['roots'],'failures',len(r['errors']),r['errors'][:1])
