from pathlib import Path
from elftools.elf.elffile import ELFFile
import json,struct,collections,gzip
R=Path('/workspaces/kprog-raw/xframe64')
a=json.loads(Path('/workspaces/kprog-raw/xframe63/measurements.json').read_text())
top=sorted((x for x in a if 'frame_chain_bytes' in x and 'frame' in x['baseline_first_refusal_class']),key=lambda x:-x['frame_chain_bytes'])[:3]
results=[]
for row in top:
 contributors=[]
 with open(row['new_B'],'rb') as stream:
  elf=ELFFile(stream)
  for fn in sorted(row['functions'],key=lambda f:-f['rounded'])[:3]:
   data=elf.get_section(fn['section_index']).data();code=[struct.unpack_from('<BBhi',data,i) for i in range(0,len(data),8)]
   start=fn['start'];symbols=[f['start'] for f in row['functions'] if f['section_index']==fn['section_index'] and f['start']>start];end=min(symbols,default=len(code))
   uses={};defs={};pred=collections.defaultdict(list);succ={};access=collections.defaultdict(list)
   pc=start
   while pc<end:
    op,regs,off,imm=code[pc];src=regs>>4;dst=regs&15;cl=op&7;mode=op&0xe0
    read=write=0
    if cl in (1,2,3) and mode in (0x60,0xc0) and (src if cl==1 else dst)==10 and off<0:
     width={0:4,8:2,16:1,24:8}[op&0x18]
     for address in range(off,off+width):
      if address>=0:continue
      bit=1<<(-address-1)
      if cl==1 or mode==0xc0:read|=bit
      if cl in (2,3):write|=bit
      slot=(-address-1)//8
      access[slot].append((pc,'load' if cl==1 else 'atomic' if mode==0xc0 else 'store'))
    uses[pc]=read;defs[pc]=write
    nextpc=pc+(2 if op==0x18 else 1);targets=[]
    if op!=0x95:
     if cl in (5,6) and op!=0x85:
      targets=[pc+1+(imm if op==0x06 else off)]
      if op&0xf0:targets.append(nextpc)
     else:targets=[nextpc]
    succ[pc]=[p for p in targets if start<=p<end]
    for p in succ[pc]:pred[p].append(pc)
    pc=nextpc
   live={pc:0 for pc in uses};work=collections.deque(reversed(uses));queued=set(uses)
   while work:
    pc=work.popleft();queued.discard(pc)
    out=0
    for p in succ[pc]:out|=live.get(p,0)
    value=uses[pc]|(out&~defs[pc])
    if value!=live[pc]:
     live[pc]=value
     for p in pred[pc]:
      if p not in queued:work.append(p);queued.add(p)
   slots=[]
   for slot,events in sorted(access.items()):
    mask=255<<(slot*8);points=[pc for pc,bits in live.items() if bits&mask];intervals=[]
    for pc in sorted(points):
     if intervals and pc<=intervals[-1][1]+1:intervals[-1][1]=pc
     else:intervals.append([pc,pc])
    unique=set(events);stores=[pc for pc,k in unique if k in ('store','atomic')];loads=[pc for pc,k in unique if k in ('load','atomic')]
    slots.append(dict(offset_lo=-8*(slot+1),offset_hi=-8*slot-1,first_access=min(pc for pc,k in unique),last_access=max(pc for pc,k in unique),store_instructions=len(stores),load_instructions=len(loads),live_in_ranges=intervals,live_instruction_count=len(points)))
   contributors.append(dict(function=fn['name'],section=fn['section'],frame_bytes=fn['frame'],rounded_bytes=fn['rounded'],instruction_range=[start,end-1],slot_count=len(slots),peak_direct_live_bytes=max((b.bit_count() for b in live.values()),default=0),slots=slots))
 results.append(dict(request=row['request'],B=row['new_B'],B_sha256=row['new_B_sha256'],chain_bytes=row['frame_chain_bytes'],contributors=contributors))
 for f in contributors:print(row['request'],'chain',row['frame_chain_bytes'],'slots',f['slot_count'],'peak_direct_live_bytes',f['peak_direct_live_bytes'])
report=dict(method='8-byte R10-relative bins, backward CFG byte liveness for direct stack memory instructions. Live-in ranges use section-local B instruction indices. Indirect stack references and call-side memory accesses are not reconstructed; this is direct-access evidence rather than LLVM allocator slot ownership.',programs=results)
with gzip.open(R/'stack-slots.json.gz','wt') as f:json.dump(report,f,indent=2)
