from elftools.elf.elffile import ELFFile
from pathlib import Path
from collections import defaultdict,deque
import struct,json,bisect
R=Path('/workspaces/kprog-raw/atetframe128')

def analyze(task,sub):
 p=Path('/workspaces/kprog-raw')/task/sub/'arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o'
 with p.open('rb') as f:
  elf=ELFFile(f); data=elf.get_section_by_name('kprobe/trusted').data(); ins=list(struct.iter_unpack('<BBhi',data));btf=elf.get_section_by_name('.BTF').data(); h=struct.unpack_from('<HBBIIIII',btf);strings=btf[h[3]+h[6]:h[3]+h[6]+h[7]]
  def string(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
  ext=elf.get_section_by_name('.BTF.ext').data();eh=struct.unpack_from('<HBBIIIIIII',ext);at=eh[3]+eh[6];end=at+eh[7];size=struct.unpack_from('<I',ext,at)[0];at+=4;lines=[]
  while at<end:
   sec,count=struct.unpack_from('<II',ext,at);at+=8
   for j in range(count):
    off,file,line,lc=struct.unpack_from('<IIII',ext,at);at+=size
    if string(sec)=='kprobe/trusted':lines.append((off//8,string(line),lc>>10))
  inds=[l[0] for l in lines]
  def source(n):
   j=bisect.bisect_right(inds,n)-1
   return dict(B=lines[j][0],statement=lines[j][1],line=lines[j][2]) if j>=0 else {}
  cells=defaultdict(list);leaders={0};succ={};ops={};N=len(ins)
  for n,(op,rs,off,imm) in enumerate(ins):
   cls=op&7;dst=rs&15;src=rs>>4
   if (cls in (2,3) and dst==10) or (cls==1 and src==10):
    width={0:4,8:2,16:1,24:8}.get(op&24,8);kind='store' if cls in (2,3) else 'load';cells[(off,width)].append(dict(B=n,kind=kind,reg=(src if kind=='store' else dst) if cls!=2 else None,immediate=imm if cls==2 else None,source=source(n)));ops[n]=(off,width,kind)
   if cls in (5,6):
    code=op&240
    if code==144:targets=[]
    elif code==128:targets=[n+1]
    elif code==0:targets=[n+1+off]
    else:targets=[n+1,n+1+off]
    succ[n]=[t for t in targets if 0<=t<N];leaders.update(succ[n]);leaders.add(n+1)
  starts=sorted(x for x in leaders if x<N); owner={};blocks={}
  for a,b in zip(starts,starts[1:]+[N]):
   blocks[a]={'end':b,'succ':succ.get(b-1,[b] if b<N else [])}
   for n in range(a,b):owner[n]=a
  # Byte-granular liveness handles partial stores and packed frame cells.
  slots=sorted(set(o for off,w in cells for o in range(off,off+w)));bits={v:1<<j for j,v in enumerate(slots)};events={};uses={};kills={};parents=defaultdict(set)
  for a,b in blocks.items():
   read=written=0;ev=[]
   for n in range(a,b['end']):
    if n not in ops:continue
    off,w,kind=ops[n];mask=sum(bits[o] for o in range(off,off+w));ev.append((n,mask,kind))
    if kind=='store':written|=mask
    else:read|=mask&~written
   events[a]=ev;uses[a]=read;kills[a]=written
   for t in b['succ']:parents[t].add(a)
  before=dict.fromkeys(blocks,0);after=dict(before);q=deque(blocks);queued=set(q)
  while q:
   a=q.popleft();queued.remove(a);live=0
   for t in blocks[a]['succ']:live|=before[t]
   after[a]=live;inc=uses[a]|(live&~kills[a])
   if inc!=before[a]:
    before[a]=inc
    for t in parents[a]-queued:q.append(t);queued.add(t)
  conflicts={o:0 for o in slots}
  for a,ev in events.items():
   live=after[a]
   for n,mask,kind in reversed(ev):
    for o in slots:
     if mask&bits[o]:conflicts[o]|=live & ~mask
     if live&bits[o]:conflicts[o]|=mask & ~bits[o]
    if kind=='store':live &= ~mask
    else:live |= mask
  reuse={}
  for off in [-576,-568,-560,-552,-544,-536,-528,-520]:
   if not all(o in bits for o in range(off,off+8)):continue
   forbidden=0
   for o in range(off,off+8):forbidden |= conflicts[o]
   reuse[off]=[t for t in range(-512,0,8) if all(o in bits for o in range(t,t+8)) and not forbidden & sum(bits[o] for o in range(t,t+8))]
  queries=[572,708,710,719,792] if task=='atetframe124' else [557,710]
  live_at={}
  for n in queries:
   a=owner[n];live=after[a]
   for i,mask,kind in reversed(events[a]):
    if i<n:break
    if kind=='store':live&=~mask
    else:live|=mask
   live_at[n]=[o for o in slots if live&bits[o]]
  out={'B':str(p),'instructions':N,'deepest_direct_frame_offset':min(o for o,w in cells),'cells':[dict(offset=o,width=w,first=v[0],last=v[-1],accesses=len(v),operations=v) for (o,w),v in sorted(cells.items())],'live_bytes_at':live_at,'direct_only_noninterference_candidates':reuse,'note':'CFG byte liveness for direct R10 accesses; address-taken accesses require MIR analysis.'}
  return out
out={task:analyze(task,sub) for task,sub in [('atetframe114','gen'),('atetframe124','array-gen'),('atetframe128','fixed-gen')]}
R.joinpath('frame-lifetimes.json').write_text(json.dumps(out,indent=2)+'\n')
for task,d in out.items():
 print(task,'deepest',d['deepest_direct_frame_offset'],'cell-widths',len(d['cells']))
 for c in d['cells']:
  if c['offset'] < -512 or c['offset']==-472:
   print(c['offset'],c['width'],c['first']['B'],c['last']['B'],c['accesses'],c['first']['source'].get('statement','')[:90])
 print('direct live bytes',[(n,len(v)) for n,v in d['live_bytes_at'].items()]);print('reuse candidates',d['direct_only_noninterference_candidates'])
