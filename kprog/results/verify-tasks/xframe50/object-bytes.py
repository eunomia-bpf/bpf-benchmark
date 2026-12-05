from pathlib import Path
from collections import Counter,deque
from elftools.elf.elffile import ELFFile
import struct,json
R=Path('/workspaces/kprog-raw/xframe50')
for obj in Path('/workspaces/kprog-raw/xframe48/gen').glob('*/trusted_x86.bpf.o'):
 records=[]
 with obj.open('rb') as f:
  for sec in ELFFile(f).iter_sections():
   if not sec['sh_flags']&4 or not sec.data():continue
   ins=list(struct.iter_unpack('<BBhi',sec.data()));n=len(ins);blocks={};leaders={0};widths={0:4,8:2,16:1,24:8}
   for i,(op,regs,off,imm) in enumerate(ins):
    if op&7 in (5,6) and op&0xf0 not in (0x80,0x90):
     target=i+1+off
     if 0<=target<n:leaders.add(target)
     if i+1<n:leaders.add(i+1)
   keys=sorted(leaders);owner={};parents={k:[] for k in keys};hist=Counter();maxdepth=0
   for j,k in enumerate(keys):
    end=keys[j+1] if j+1<len(keys) else n;ops=[];use=kill=0
    for i in range(k,end):
     op,regs,off,imm=ins[i];owner[i]=k
     if op&7 in (1,2,3) and op&0xe0==0x60 and ((regs>>4) if op&7==1 else regs&15)==10 and off<0:
      w=widths[op&0x18];maxdepth=max(maxdepth,-off)
      if off+w>0:continue
      mask=((1<<w)-1)<<(-off-w);rd=mask if op&7==1 else 0;wr=0 if rd else mask
      hist[('read' if rd else 'write',w)]+=1
      use|=rd&~kill;kill|=wr;ops.append((i,rd,wr,off,w))
    op,regs,off,imm=ins[end-1];succ=[]
    if op&7 in (5,6) and op&0xf0 not in (0x80,0x90):
     if 0<=end+off<n:succ.append(end+off)
     if op&0xf0!=0 and end<n:succ.append(end)
    elif not (op&7==5 and op&0xf0==0x90) and end<n:succ.append(end)
    blocks[k]=dict(ops=ops,use=use,kill=kill,succ=succ)
   for k,b in blocks.items():
    for c in b['succ']:parents[c].append(k)
   before={k:0 for k in keys};q=deque(keys);queued=set(keys)
   while q:
    k=q.popleft();queued.remove(k);b=blocks[k];live=0
    for c in b['succ']:live|=before[c]
    inc=b['use']|(live&~b['kill'])
    if inc!=before[k]:
     before[k]=inc
     for a in parents[k]:
      if a not in queued:queued.add(a);q.append(a)
   peak=0;loc=None
   for k,b in blocks.items():
    live=0
    for c in b['succ']:live|=before[c]
    if live.bit_count()>peak:peak=live.bit_count();loc=dict(block=k,at='exit')
    for i,rd,wr,off,w in reversed(b['ops']):
     live=(live&~wr)|rd
     if live.bit_count()>peak:peak=live.bit_count();loc=dict(block=k,instruction=i,offset=off,width=w)
   rec=dict(section=sec.name,instructions=n,blocks=len(keys),frame_bytes=maxdepth,access_widths=[dict(operation=k[0],width=k[1],count=v) for k,v in sorted(hist.items())],direct_byte_peak=peak,peak_location=loc,entry_live_bytes=before[0].bit_count(),entry_offsets=[-i-1 for i in range(maxdepth) if before[0]&(1<<i)])
   records.append(rec)
 post=obj.parent.name[-11:];(R/(post+'-object-bytes.json')).write_text(json.dumps(dict(object=str(obj),sections=records),indent=2))
 print(post,[(x['section'],x['frame_bytes'],x['direct_byte_peak'],x['entry_live_bytes'],x['access_widths']) for x in records],flush=True)
