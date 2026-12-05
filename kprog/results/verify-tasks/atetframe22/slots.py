from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,collections,gzip,bisect,time
R=Path('/workspaces/kprog-raw/atetframe22'); G=Path('/workspaces/kprog-raw/atetframe21/candidate/gen');rows=[]
for p in sorted(G.glob('*/trusted_arm64.bpf.o')):
 started=time.monotonic();req=p.parent.name
 with p.open('rb') as f:
  elf=ELFFile(f);ins=list(struct.iter_unpack('<BBhi',elf.get_section_by_name('kprobe/trusted').data()));loc=[]
  for cu in elf.get_dwarf_info().iter_CUs():
   lp=elf.get_dwarf_info().line_program_for_CU(cu)
   if not lp:continue
   for ent in lp.get_entries():
    st=ent.state
    if st and not st.end_sequence:
     fe=lp['file_entry'][st.file if lp['version']>=5 else st.file-1];loc.append((st.address,fe.name.decode(),st.line,st.column))
 loc.sort();addresses=[x[0] for x in loc];n=len(ins);uses=[0]*n;defs=[0]*n;succ=[None]*n;pred=[[] for _ in ins];access={};depth=0
 for i,(c,r,o,m) in enumerate(ins):
  cl=c&7;dst=r&15;src=r>>4
  if cl==1 and src==10 or cl in (2,3) and dst==10:
   size={0:4,8:2,16:1,24:8}[c&24];assert o<0 and o+size<=0,(i,c,r,o);depth=max(depth,-o)
   mask=((1<<size)-1)<<(-o-size);(uses if cl==1 else defs)[i]=mask;access[i]=(o,size,'read' if cl==1 else 'write')
  if cl in (5,6):
   op=c&240
   s=[] if op==0x90 else [i+1] if op==0x80 else [i+1+(m if cl==6 else o)] if op==0 else [i+1,i+1+o]
  else:s=[i+(2 if c==0x18 else 1)]
  succ[i]=[j for j in s if 0<=j<n]
  for j in succ[i]:pred[j].append(i)
 live=[0]*n;todo=collections.deque(range(n-1,-1,-1));queued=bytearray([1])*n;visits=0
 while todo:
  i=todo.popleft();queued[i]=0;out=0
  for j in succ[i]:out|=live[j]
  new=uses[i]|(out&~defs[i])
  if new!=live[i]:
   live[i]=new
   for j in pred[i]:
    if not queued[j]:todo.append(j);queued[j]=1
  visits+=1
 for i in range(n):
  out=0
  for j in succ[i]:out|=live[j]
  assert live[i]==uses[i]|(out&~defs[i])
 peak=max(range(n),key=lambda i:live[i].bit_count());peakmask=live[peak];m=peakmask;seen=[0]*n;todo=collections.deque((i,m) for i in pred[peak]);stores={}
 while todo:
  i,mask=todo.popleft();mask&=~seen[i]
  if not mask:continue
  seen[i]|=mask;hit=mask&defs[i]
  if hit:stores[i]=stores.get(i,0)|hit
  remaining=mask&~defs[i]
  if remaining:
   for j in pred[i]:todo.append((j,remaining))
 def origin(reg,end,steps=0):
  if steps>10:return None
  for j in range(end-1,max(-1,end-70),-1):
   c,r,o,m=ins[j];cl=c&7;dst=r&15;src=r>>4
   if cl in (5,6):return None
   if dst!=reg or cl not in (1,4,7) and c!=0x18:continue
   if c==0x79 and src==10:return dict(root=o,load=j,delta=0)
   if c==0xbf and o==0:return origin(src,j,steps+1)
   if c in (0x07,0x17):
    result=origin(dst,j,steps+1)
    if result and 'delta' in result:result['delta']+=m if c==0x07 else -m
    elif result and 'constant' in result:result['constant']+=m if c==0x07 else -m
    return result
   if c in (0xb7,0xb4):return dict(constant=m)
   return dict(op=c,B=j)
  return None
 records=[]
 for i,mask in sorted(stores.items()):
  k=bisect.bisect_right(addresses,i*8)-1;where=loc[k][1:] if k>=0 else ('?',0,0);c,r,o,m=ins[i]
  records.append(dict(B=i,offset=o,size=access[i][1],live_bytes=mask.bit_count(),location=where,origin=origin(r>>4,i) if c&7==3 else dict(constant=m)))
 slots=collections.Counter()
 for rec in records:
  if rec['origin'] and 'root' in rec['origin']:slots[(rec['origin']['root'],rec['origin']['delta'])]+=1
 row=dict(request=req,B=str(p),source_commit=json.loads((p.parent/'gen.json').read_text())['source_commit'],frame_bytes=depth,instructions=n,direct_live_peak_B=peak,direct_live_peak_bytes=peakmask.bit_count(),direct_live_peak_offsets=sorted({o for _,(o,sz,mode) in access.items() if peakmask&(((1<<sz)-1)<<(-o-sz))}),reaching_stores=records,reaching_affine_roots=[dict(root=k[0],delta=k[1],stores=v) for k,v in slots.most_common()],equations_checked=n,seconds=round(time.monotonic()-started,3))
 rows.append(row)
 with gzip.open(R/(req+'-live.json.gz'),'wt') as f:json.dump(dict(live_in=[hex(x) for x in live],successors=succ,direct_accesses=[(i,*a) for i,a in access.items()]),f,separators=(',',':'))
 print(req.split('-post-')[-1], 'frame',depth,'direct-live',peakmask.bit_count(),'peak B',peak,'stores',len(records),'affine',sum(slots.values()),'equations',n,flush=True)
 (R/'slots.json').write_text(json.dumps(rows,indent=2)+'\n')
