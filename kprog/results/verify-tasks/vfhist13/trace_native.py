import re,json
from pathlib import Path
from collections import deque
raw=Path('/workspaces/kprog-raw/vfhist13')
ins={}
for line in (raw/'native-disassembly.txt').read_text().splitlines():
 m=re.match(r'\s*([0-9a-f]+):\s+(?:[0-9a-f]{2}\s+)+\s*([a-z][a-z0-9]*)\s*(.*)',line)
 if m:ins[int(m[1],16)]=(m[2],m[3],line.strip())
pcs=sorted(ins);succ={};defs={}
for i,pc in enumerate(pcs):
 op,args,_=ins[pc];nx=pcs[i+1:i+2]
 target=re.match(r'([0-9a-f]+) <',args)
 if op=='ret': edges=[]
 elif op=='jmp': edges=[int(target[1],16)] if target else []
 elif op.startswith('j'): edges=nx+([int(target[1],16)] if target else [])
 else:edges=nx
 succ[pc]=[n for n in edges if n in ins]
 dst=args.split(',')[0]
 if op not in ('cmp','test','push') and dst in ('r13','r13d','r13w','r13b'):defs[pc]=pc
parents={pc:[] for pc in pcs}
for pc,edges in succ.items():
 for n in edges:parents[n].append(pc)
before={pc:(set(),set()) for pc in pcs};after={pc:(set(),set()) for pc in pcs}
q=deque(pcs);queued=set(pcs)
while q:
 pc=q.popleft();queued.remove(pc)
 entry=({'entry'}, {'entry-stack'}) if pc==pcs[0] else (set(),set())
 for p in parents[pc]:
  entry[0].update(after[p][0]);entry[1].update(after[p][1])
 before[pc]=entry
 op,args,_=ins[pc]
 r,cell=map(set,entry)
 if pc in defs:
  r=cell if op=='mov' and args=='r13,QWORD PTR [rsp+0x30]' else {pc}
 if op=='mov' and args=='QWORD PTR [rsp+0x30],r13':cell=set(r)
 new=(r,cell)
 if new!=after[pc]:
  after[pc]=new
  for n in succ[pc]:
   if n not in queued:q.append(n);queued.add(n)
record=dict(request='post-x5cCW4',native_object='/workspaces/kprog-raw/vfhist11/gen/x86_kvm_corpus_20261201_143829_608812-post-x5cCW4/trusted_x86.proof.o',target='0x142f',predecessors=[hex(p) for p in parents[0x142f]],reaching_r13_definitions=[hex(p) if isinstance(p,int) else p for p in before[0x142f][0]],definition=ins[0xdb][2],native_spill='0x29a mov [rsp+0x30],r13',native_reloads=['0x19be','0x1b52','0x1b75'],lookup_map_relocation='0xc1 config_map',lookup_helper_relocation='0xce bpf_map_lookup_elem',nonnull_branch='0xd2 test rax,rax; 0xd5 je 0x1428; continuation to 0xdb',native_base_offset_before_add=[0,0],native_base_offset_after_add=[16,16],tag_constants=dict(STACK=4,MAP_VALUE=6),B_generation_commit='96dc97bca44677eab96dc2b4bfffdbea2ec9e1ba',B_spill='B46 stores entry scalar to fp-432',B_tag_store='B878 writes constant 6 to fp-132',B_tag_reload='B7766 reads fp-132 as scalar [0,2^32-1]; B7768 masks to [0,255]',B_branch='B7770 permits tag 4',B_refusal=dict(instruction=7773,processed=586),interpretation='The native map-relative offset is finite. The checker explores a stack-tag case after losing the constant map-value tag; that case uses the unrelated entry stack-base scalar at fp-432.')
assert before[0x142f][0]=={0xdb},record
assert parents[0x142f]==[0x357],record
(raw/'native-interval.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:record[k] for k in ['predecessors','reaching_r13_definitions','native_base_offset_before_add','native_base_offset_after_add']}))
