import sys,json,pickle
from pathlib import Path
root=Path(sys.argv[1]);sys.path.insert(0,str(root/'kprog/x86'));import trusted_specializer as t
g=t.gen
old=Path('/workspaces/kprog-raw/copyhelper62/gen-x86/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp')
_,functions,_,_=g.parse_native_linked_program('trusted_x86',old)
body,states=pickle.loads(Path('/workspaces/kprog-raw/copyhelper66/snapshots.pkl').read_bytes());regs=list(dict.fromkeys(r[0] for r in g.REGS.values()));ri={r:n for n,r in enumerate(regs)}
parents=[s for (c,pc),s in states.items() if pc==0x1089]
assert len(parents)==1
parent=parents[0]
assert parent.aliases[ri['X86_RDX']]==-248 and parent.aliases[ri['X86_RSP']]==-296
callback_target=next(i.reloc_target for i in body if i.addr==0x1076)
cb=next(b for b in functions.values() if b[0].addr==callback_target);by={i.addr:i for i in cb};nxt={a.addr:b.addr for a,b in zip(cb,cb[1:])}
U=frozenset({('unknown',0)});E=frozenset({('external',0)});S=frozenset({('scalar',0)})
def reg(op):
 r=g.reg_info(op);return r[0] if r else None
def shift(v,n):return frozenset((k,off+n if k in {'context','local'} else off) for k,off in v)
def addr(op,st):
 base,ix,scale,off=g.parse_mem_terms(op);v=shift(st.get(base,U),off)
 if ix!='X86_REG_NONE':
  iv=st.get(ix,U)
  if any(k not in {'scalar','external'} for k,o in iv) or any(k in {'context','local'} for k,o in v):return U
 return v
facts={cb[0].addr:{'X86_RSI':frozenset({('context',0)}),'X86_RDI':S,'X86_RSP':frozenset({('local',0)})}};queue=list(facts);writes={};failures={};store_sources={}
while queue:
 pc=queue.pop();i=by[pc];st=facts[pc].copy();a=i.operands;op=i.mnemonic
 if a and g.is_mem(a[0]) and op not in {'cmp','test','lea'}:
  writes[pc]=(addr(a[0],st),g.operand_width(a[0])//8)
  store_sources[pc]=st.get(reg(a[1]),U) if op=='mov' and len(a)==2 and reg(a[1]) else S if op=='mov' and len(a)==2 and g.is_int(a[1]) else U
 if op=='call':
  if i.reloc_symbol not in {'bpf_probe_read_user','memset'}:failures[pc]='unknown call'
  else:
   # All source callback read sizes are constant; read below from defining ESI.
   size=st.get('SIZE',None)
   if not isinstance(size,int) and any(k!='external' for k,o in st.get('X86_RDI',U)):failures[pc]='unknown helper length'
   writes[pc]=(st.get('X86_RDI',U),size if isinstance(size,int) else -1)
  st['X86_RAX']=S
  for r,_ in i.effects.writes:
   if r!='X86_RSP':st[r]=S
 elif op=='push':st['X86_RSP']=shift(st.get('X86_RSP',U),-8)
 elif op=='pop':
  if a:st[reg(a[0])]=U
  st['X86_RSP']=shift(st.get('X86_RSP',U),8)
 elif a and reg(a[0]) and op not in {'cmp','test'} and not op.startswith('j'):
  r=reg(a[0]);width=g.reg_info(a[0])[1];v=U
  if op=='mov' and len(a)==2:
   if g.reg_info(a[1]):v=st.get(reg(a[1]),U)
   elif g.is_int(a[1]):v=S
   elif g.is_mem(a[1]):
    av=addr(a[1],st);vs=set()
    for k,off in av:
     absolute=-248+off
     vs.add(('external',off) if k=='context' and parent.pointers.get(absolute) is False and absolute in parent.cell_tags and not parent.cell_tags[absolute]&16 else ('unknown',0))
    v=frozenset(vs)
  elif op=='lea' and len(a)==2:v=addr(a[1],st)
  elif op in {'add','sub'} and len(a)==2 and g.is_int(a[1]):v=shift(st.get(r,U),g.parse_int(a[1])*(1 if op=='add' else -1))
  elif op in {'add','sub','adc','sbb','inc','dec','and','or','xor','shl','shr','sar','neg','not','imul'}:
   source=st.get(reg(a[1]),S) if len(a)>1 else S
   if all(k in {'scalar','external'} for k,o in st.get(r,U)|source):v=frozenset((k,o) for k,o in st.get(r,U)|source if k=='external') or S
  if width<=32:v=S
  st[r]=v
  if r=='X86_RSI':st['SIZE']=g.parse_int(a[1]) if op=='mov' and len(a)==2 and g.is_int(a[1]) else None
 edges=[] if op=='ret' else [nxt.get(pc)] if op!='jmp' else []
 if op.startswith('j') and a and g.has_direct_branch_target(a[0]):edges.append(g.branch_target(a[0]))
 for dest in edges:
  if dest not in by:continue
  if dest not in facts:merged=st
  else:
   merged={}
   for r in set(facts[dest])|set(st):
    left,right=facts[dest].get(r,U),st.get(r,U)
    merged[r]=(left if left==right else None) if r=='SIZE' else left|right
  if dest not in facts or merged!=facts[dest]:facts[dest]=merged;queue.append(dest)
rows=[dict(pc=hex(pc),origins=sorted(v),width=n,source_origins=sorted(store_sources.get(pc,U))) for pc,(v,n) in sorted(writes.items())]
unknown=[r for r in rows if any(k not in {'context','local','external','scalar'} for k,o in r['origins'])]
external_roots=sorted({off for row in rows for kind,off in row['origins'] if kind=='external'})
context_ranges=[(off,off+row['width']) for row in rows for kind,off in row['origins'] if kind=='context']
readonly_roots=all(not any(start<off+8 and end>off for start,end in context_ranges) for off in external_roots)
stable_roots=all(all(start>=off+8 or start+row['width']<=off or start==off and row['width']==8 and all(k in {'scalar','external'} for k,o in row['source_origins']) for row in rows for kind,start in row['origins'] if kind=='context') for off in external_roots)
disjoint=stable_roots and not unknown and not failures and all(all(k=='external' or k=='context' and -248+o>=-248 or k=='local' and o+n<=0 for k,o in r['origins']) for r in rows for n in [r['width']])
out=dict(roots_preserved_by_full_width_stores=stable_roots,external_context_roots=external_roots,roots_readonly=readonly_roots,disjoint_from_spills=disjoint,callback='cwd_read_v61',caller_context=-248,caller_rsp=str(parent.aliases[ri['X86_RSP']]),writes=rows,unknown=unknown,failures={hex(k):v for k,v in failures.items()})
Path('/workspaces/kprog-raw/copyhelper67/callback-writes.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='writes'}))
