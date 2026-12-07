"""Record direct control-flow definitions of the selected spill."""
from pathlib import Path
import bisect, collections, json, struct
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe255')
M=json.loads(Path('/workspaces/repository/kprog/results/verify-tasks/atetframe253/source-map.json').read_text())
rows=M['sections'][M['main']];starts=[x['B'] for x in rows]
def loc(n):return rows[bisect.bisect_right(starts,n)-1]
B=Path('/workspaces/kprog-raw/atetframe250/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o')
with B.open('rb') as f:data=ELFFile(f).get_section_by_name(M['main']).data()
ops={};n=0
while n<len(data)//8:
 op,reg,off,imm=struct.unpack_from('<BBhi',data,n*8)
 ops[n]=(op,reg&15,reg>>4,off,imm);n+=2 if op==0x18 else 1
pred=collections.defaultdict(list)
for n,(op,dst,src,off,imm) in ops.items():
 cls=op&7;kind=op&0xf0;nxt=n+(2 if op==0x18 else 1)
 if cls in [5,6] and kind==0:targets=[n+1+(imm if cls==6 else off)]
 elif cls in [5,6] and kind not in [0x80,0x90]:targets=[nxt,n+1+off]
 elif cls in [5,6] and kind==0x90:targets=[]
 else:targets=[nxt]
 for p in targets:
  if p in ops:pred[p].append(n)
def traverse(checkpoint,stop):
 todo=list(pred[checkpoint]);seen=set();found=[]
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n)
  if stop(ops[n]):found.append({'B':n,'source':loc(n),'instruction_fields':ops[n]})
  else:todo.extend(pred[n])
 return {'visited_nodes':len(seen),'definitions':sorted(found,key=lambda x:x['B'])}
sizes={0:4,8:2,16:1,24:8}
spill=traverse(8006,lambda o:(o[0]&7) in [2,3] and o[1]==10 and o[3]<=-312<o[3]+sizes[o[0]&0x18])
parents={str(n):traverse(n,lambda o:((o[0]&7) in [0,1,4,7] and o[1]==1 and not ((o[0]&7) in [4,7] and (o[0]&0xf0)!=0xb0) and not ((o[0]&7) in [4,7] and o[0]&8 and o[2]==1)) or o[0]==0x85) for n in [27784,49163]}
result={'checkpoint':8006,'scope':'Direct stores overlapping fp-312; source-register tracing skips unary/arithmetic self-updates. Indirect alias stores and path feasibility are not resolved.','spill':spill,'scalar_writer_r1_inputs':parents}
(R/'slot312-source-inputs.json').write_text(json.dumps(result,indent=2)+'\n')
print('spill definitions',[x['B'] for x in spill['definitions']])
for n,q in parents.items():print('writer',n,'r1 inputs',[(x['B'],x['source'].get('P'),x['source'].get('native')) for x in q['definitions']][:12])
