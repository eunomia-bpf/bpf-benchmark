from pathlib import Path
from elftools.elf.elffile import ELFFile
import json,struct,collections,gzip
R=Path('/workspaces/kprog-raw/xframe64');a=json.loads((R/'measurements.json').read_text())
rows=sorted((x for x in a if 'frame_chain_bytes'in x and 'frame'in x['baseline_first_refusal_class']),key=lambda x:-x['frame_chain_bytes'])[:3];out=[]
for x in rows:
 fs=[]
 with open(x['new_B'],'rb') as f:
  elf=ELFFile(f)
  for fn in sorted(x['functions'],key=lambda f:-f['rounded'])[:3]:
   data=elf.get_section(fn['section_index']).data();slots={}
   for pc in range(fn['start'],len(data)//8):
    op,regs,off,imm=struct.unpack_from('<BBhi',data,pc*8);cl=op&7
    if cl not in (1,2,3) or op&0xe0!=0x60 or (regs>>4 if cl==1 else regs&15)!=10 or off>=0:continue
    width={0:4,8:2,16:1,24:8}[op&0x18]
    for slot in set((-address-1)//8 for address in range(off,min(0,off+width))):
     q=slots.setdefault(slot,dict(offset_lo=-8*(slot+1),offset_hi=-8*slot-1,first_access=pc,last_access=pc,first_store=None,last_store=None,first_load=None,last_load=None,stores=0,loads=0))
     kind='load' if cl==1 else 'store';q['last_access']=pc;q[kind+'s']+=1
     if q['first_'+kind] is None:q['first_'+kind]=pc
     q['last_'+kind]=pc
   fs.append(dict(function=fn['name'],frame=fn['frame'],rounded=fn['rounded'],slots=list(slots.values())))
 out.append(dict(request=x['request'],chain_bytes=x['frame_chain_bytes'],B=x['new_B'],B_sha256=x['new_B_sha256'],contributors=fs))
 print(x['request'],x['frame_chain_bytes'],'slot_bins',sum(len(z['slots']) for z in fs))
with gzip.open(R/'slot-access.json.gz','wt') as f:json.dump(dict(method='Observed direct R10-relative stack accesses grouped into eight-byte bins. First/last access, definition and read indices are observed access spans, not CFG liveness or allocator slot ownership. CFG live-in analysis remains in slots.py.',programs=out),f,indent=2)
