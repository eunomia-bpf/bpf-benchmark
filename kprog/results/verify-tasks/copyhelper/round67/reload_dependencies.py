# Usage: python3 analyze.py WORKTREE SNAPSHOTS.pkl OUTPUT.json
import sys,pickle
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1])/'kprog/x86'));import trusted_specializer as t
body,states=pickle.loads(Path(sys.argv[2]).read_bytes());g=t.gen
regs=list(dict.fromkeys(r[0] for r in g.REGS.values()));ri={r:n for n,r in enumerate(regs)}
by={i.addr:i for i in body};contexts={}
for (c,pc),st in states.items():contexts.setdefault(pc,[]).append(st)
pred={pc:set() for pc in by}
for n,i in enumerate(body):
 edges=[] if i.mnemonic in {'ret','jmp'} else [body[n+1].addr] if n+1<len(body) else []
 if i.mnemonic.startswith('j') and i.operands and g.has_direct_branch_target(i.operands[0]):edges.append(g.branch_target(i.operands[0]))
 for pc in edges:
  if pc in pred:pred[pc].add(i.addr)
def at(i,operand):
 base,ix,scale,off=g.parse_mem_terms(operand);a=[s.aliases[ri[base]]+off for s in contexts.get(i.addr,[]) if base in ri and type(s.aliases[ri[base]]) is int and ix=='X86_REG_NONE'];return a[0] if a and len(set(a))==1 else None
import json
helper_proofs=[]
def helper_disjoint(pc,slot,length_register):
 call_pc=pc
 pending=[(pc,'X86_RDI')];visited=set();roots=[]
 sizes=[s.constants[ri[length_register]] for s in contexts.get(pc,[])]
 length=sizes[0] if sizes and len(set(sizes))==1 else None
 def safe(st,reg):
  alias=st.aliases[ri[reg]]
  return alias is False and not st.tags[ri[reg]]&16 or type(alias) is int and (alias>=slot+8 or length is not None and 0<=length<2**32 and alias+length<=slot)
 while pending:
  pc,reg=pending.pop()
  if (pc,reg) in visited:continue
  visited.add((pc,reg));ss=contexts.get(pc,[])
  if ss and all(safe(st,reg) for st in ss):roots.append(hex(pc));continue
  if not pred.get(pc):return False
  for parent in pred[pc]:
   i=by[parent];a=i.operands
   if i.effects is None:return False
   if reg not in dict(i.effects.writes):pending.append((parent,reg));continue
   dst=g.reg_info(a[0]) if a else None
   if dst!=(reg,64,0) or len(a)!=2:return False
   src=g.reg_info(a[1])
   if i.mnemonic=='mov' and src and src[1:]==(64,0):pending.append((parent,src[0]));continue
   if i.mnemonic=='lea' and g.is_mem(a[1]):
    offset=at(i,a[1])
    if offset is not None and (offset>=slot+8 or length is not None and 0<=length<2**32 and offset+length<=slot):roots.append(hex(parent));continue
   return False
 if roots:helper_proofs.append(dict(call=hex(call_pc),slot=slot,roots=roots,length=length))
 return bool(roots)
pending=[(0x4758,'X86_RDI')];seen=set();roots=[];failures=[];paths={pending[0]:None}
def add(pc,v,from_):
 pair=(pc,v)
 if pair not in paths:paths[pair]=from_
 pending.append(pair)
while pending:
 pc,reg=pending.pop();key=(pc,reg)
 if key in seen:continue
 seen.add(key);ss=contexts.get(pc,[])
 if isinstance(reg,str) and ss and all(s.aliases[ri[reg]] is False and not s.tags[ri[reg]]&16 for s in ss):roots.append(key);continue
 if isinstance(reg,int) and ss and all(reg in s.cell_tags and not s.cell_tags[reg]&16 and s.pointers.get(reg) is False for s in ss):roots.append(key);continue
 if not pred[pc]:failures.append((key,'entry'));continue
 for p in pred[pc]:
  i=by[p];a=i.operands
  if i.effects is None:failures.append((key,'unknown-effects',hex(p)));continue
  if isinstance(reg,int):
   if i.mnemonic=='call':
    symbol=i.reloc_symbol
    if symbol=='bpf_map_lookup_elem' or symbol=='bpf_loop' and i.addr==0x1089 and json.loads(Path('/workspaces/kprog-raw/copyhelper67/callback-writes.json').read_text())['disjoint_from_spills']:
     add(p,reg,key);continue
    if symbol in {'memset','memcpy','bpf_probe_read_user','bpf_probe_read_kernel','bpf_probe_read','bpf_probe_read_user_str','bpf_probe_read_kernel_str'}:
     size_reg='X86_RDX' if symbol in {'memset','memcpy'} else 'X86_RSI'
     if helper_disjoint(p,reg,size_reg):add(p,reg,key);continue
     dests=[(st.aliases[ri['X86_RDI']],st.constants[ri[size_reg]]) for st in contexts.get(p,[])]
     if dests and all(type(dst) is int and (dst>=reg+8 or n is not None and 0<=n<2**32 and dst+n<=reg) for dst,n in dests):add(p,reg,key);continue
     add(p,'X86_RDI',key);add(p,reg,key);continue
    failures.append((key,'stack-call',hex(p)));continue
   if i.mnemonic in {'push','pop','rep'}:failures.append((key,'stack-call',hex(p)));continue
   if a and g.is_mem(a[0]) and i.mnemonic not in {'cmp','test','lea'}:
    slot=at(i,a[0]);width=g.operand_width(a[0])//8
    if slot is not None and slot<reg+8 and slot+width>reg:
     src=g.reg_info(a[1]) if len(a)>1 else None
     if slot==reg and width==8 and i.mnemonic=='mov' and src and src[1:]==(64,0):add(p,src[0],key)
     elif slot==reg and width==8 and i.mnemonic=='mov' and g.is_int(a[1]):roots.append(key)
     elif slot==reg and width==8 and i.mnemonic in {'add','sub'} and g.is_int(a[1]):add(p,reg,key)
     else:failures.append((key,'overlap',hex(p)))
     continue
    if slot is None:
     base,ix,_,_=g.parse_mem_terms(a[0])
     if base not in ri:failures.append((key,'unknown-base',hex(p)));continue
     add(p,base,key)
     if ix!='X86_REG_NONE':add(p,ix,key)
   add(p,reg,key);continue
  if i.mnemonic=='call' and reg=='X86_RSP' and i.reloc_symbol and g.is_helper_symbol(i.reloc_symbol):add(p,reg,key);continue
  if reg not in dict(i.effects.writes):add(p,reg,key);continue
  if i.mnemonic=='call' and reg=='X86_RAX' and i.reloc_symbol=='bpf_map_lookup_elem':roots.append(key);continue
  dst=g.reg_info(a[0]) if a else None
  if dst==(reg,32,0) and i.mnemonic=='xor' and len(a)==2 and a[0]==a[1]:roots.append(key);continue
  if dst==(reg,32,0) and i.mnemonic=='and' and len(a)==2 and g.is_int(a[1]) and 0<=g.parse_int(a[1])<2**31:roots.append(key);continue
  if dst!=(reg,64,0) or len(a)!=2:failures.append((key,'register-write',hex(p)));continue
  src=g.reg_info(a[1])
  if i.mnemonic=='mov' and src and src[1:]==(64,0):add(p,src[0],key)
  elif i.mnemonic=='mov' and g.is_mem(a[1]):
   slot=at(i,a[1])
   if slot is not None:add(p,slot,key)
   else:failures.append((key,'unknown-load',hex(p)))
  elif i.mnemonic=='lea' and g.is_mem(a[1]):
   base,ix,_,_=g.parse_mem_terms(a[1])
   if base in ri:add(p,base,key)
   else:failures.append((key,'lea-base',hex(p)))
   if ix!='X86_REG_NONE':add(p,ix,key)
  elif i.mnemonic in {'add','sub','adc','sbb'} and src and src[1:]==(64,0):add(p,reg,key);add(p,src[0],key)
  elif i.mnemonic in {'add','sub','adc','sbb'} and g.is_int(a[1]):add(p,reg,key)
  else:failures.append((key,'unsupported-definition',hex(p)))
from collections import Counter
out=dict(queries=len(seen),roots=len(roots),failures=len(failures),reasons=dict(Counter(x[1] for x in failures)),first=failures[:12],obligations=[dict(pc=hex(int(f[-1],16)),reason=f[1],query=[hex(f[0][0]),f[0][1]],op=by[int(f[-1],16)].mnemonic,args=by[int(f[-1],16)].operands,symbol=by[int(f[-1],16)].reloc_symbol) for f in failures if len(f)>2]);Path(sys.argv[3]).write_text(json.dumps(out,indent=2));print(json.dumps(out))

traces=[]
for failure in failures:
 chain=[];cursor=failure[0]
 while cursor is not None:
  pc,v=cursor;i=by[pc];chain.append(dict(pc=hex(pc),value=v,op=i.mnemonic,args=i.operands,symbol=i.reloc_symbol));cursor=paths.get(cursor)
 traces.append(dict(failure=failure,path=list(reversed(chain))))
Path('/workspaces/kprog-raw/copyhelper67/dependency-paths.json').write_text(json.dumps(traces,indent=2))


Path('/workspaces/kprog-raw/copyhelper67/helper-disjoint.json').write_text(json.dumps(helper_proofs,indent=2))
print('HELPER_PROOFS',len(helper_proofs))
