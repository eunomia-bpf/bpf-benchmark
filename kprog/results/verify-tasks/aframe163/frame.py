import sys,struct
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import io,subprocess,os
def _open(path):
 if not os.path.exists(path) and os.path.exists(path+'.zst'):
  return io.BytesIO(subprocess.check_output(['zstd','-dcq',path+'.zst'],stdin=subprocess.DEVNULL))
 return open(path,'rb')
from elftools.elf.elffile import ELFFile

def frame(path):
 with _open(str(path)) as f:
  e=ELFFile(f);sections=[]
  for sec in e.iter_sections():
   if not sec['sh_flags']&4:continue
   data=sec.data();depth=0;at=[]
   for i in range(0,len(data)-7,8):
    op,regs,off,imm=struct.unpack_from('<BBhi',data,i);cls=op&7;dst=regs&15;src=regs>>4
    # Direct stack memory and frame-address construction, with instruction evidence.
    d=-off if ((cls==1 and src==10) or (cls in (2,3) and dst==10)) and off<0 else 0
    if i>=8 and cls in (4,7) and op&0xf0==0 and not op&8 and imm<0:
     po,pr,_,_=struct.unpack_from('<BBhi',data,i-8)
     if po==0xbf and pr>>4==10 and pr&15==dst:d=max(d,-imm)
    if d>depth:depth=d;at=[i//8]
    elif d and d==depth:at.append(i//8)
   sections.append(dict(section=sec.name,frame_bytes=depth,instructions=at[:8]))
  return dict(max_frame=max((x['frame_bytes'] for x in sections),default=0),sections=sections,measurement='maximum emitted direct r10 access or r10-derived constant address per executable section; checker depth recorded separately')
