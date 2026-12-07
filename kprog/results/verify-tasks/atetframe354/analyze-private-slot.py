from pathlib import Path
import bisect,collections,json,struct
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe354')
OLD=Path('/workspaces/kprog-raw/atetframe350')
B=OLD/'gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o'
m=json.loads((OLD/'source-map.json').read_text());m.sort(key=lambda x:x['B']);keys=[v['B'] for v in m]
def source(n):
 i=bisect.bisect_right(keys,n)-1
 return {k:m[i].get(k) for k in ('P','text','source_line_matches')} if i>=0 else {}
with B.open('rb') as f:
 e=ELFFile(f);d=e.get_section_by_name('kprobe/trusted').data()
a=[struct.unpack_from('<BBhi',d,i) for i in range(0,len(d),8)]
widths={0:4,8:2,16:1,24:8}
q=[17142];seen=set();hits=[];exits=[];calls=[]
while q:
 n=q.pop()
 if n in seen or not 0<=n<len(a):continue
 seen.add(n);op,rs,off,imm=a[n];cls=op&7;kind=None
 direct=(cls==1 and rs>>4==10) or (cls in (2,3) and rs&15==10)
 width=widths[op&24]
 if direct and off < -256 and off+width > -264:kind='read' if cls==1 else 'write'
 if kind:
  hits.append(dict(B=n,access=kind,offset=off,width=width,**source(n)));continue
 if op==0x95:exits.append(n);continue
 if op==0x85:calls.append(n)
 if op in (5,6):q.append(n+1+(off if op==5 else imm))
 elif cls in (5,6) and op&240 not in (128,144):q.extend((n+1,n+1+off))
 else:q.append(n+(2 if op==24 else 1))
addresses=[]
for n,(op,rs,off,imm) in enumerate(a):
 if op==0xbf and rs>>4==10:
  dst=rs&15
  if n+1<len(a):
   nxt=a[n+1]
   if nxt[0]==7 and nxt[1]&15==dst and nxt[3]==-264:addresses.append(n)
report=dict(source_commit='8a2ee35673a7b56c1337fbb1bb629add66feea7c',request='post-JJoagQ',head=17142,slot=-264,bytes=8,visited_instructions=len(seen),first_direct_accesses=sorted(hits,key=lambda x:x['B']),exit_without_access=exits,call_sites_before_access=calls,adjacent_frame_address_constructions=addresses,scope='Intraprocedural bytecode CFG with direct overlapping frame accesses. Calls continue at the next instruction. Indirect address aliases and callee memory effects are not established by this diagnostic.')
(R/'private-slot-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(visited=len(seen),first_reads=sum(h['access']=='read' for h in hits),first_writes=sum(h['access']=='write' for h in hits),exits=len(exits),calls=len(calls),adjacent_address_constructions=addresses)))
