import bisect,collections,json,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe184');K='x86_kvm_corpus_20261201_164031_677736-post-0s9h2j'
def analyze(task,commit):
 p=Path('/workspaces/kprog-raw')/task/'gen'/K/'trusted_x86.bpf.o'
 with p.open('rb') as f:
  e=ELFFile(f);code=e.get_section_by_name('kprobe/trusted').data();b=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data()
 h=struct.unpack_from('<I',b,4)[0];so,sl=struct.unpack_from('<II',b,16);strings=b[h+so:h+so+sl]
 def string(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
 h=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);buf=ext[h+lo:h+lo+ll];size=struct.unpack_from('<I',buf)[0];pos=4;records=[]
 while pos<len(buf):
  sec,count=struct.unpack_from('<II',buf,pos);pos+=8
  for _ in range(count):
   off,file,line,lc=struct.unpack_from('<IIII',buf,pos);pos+=size
   if string(sec)=='kprobe/trusted':records.append(dict(B=off//8,text=string(line),line=lc>>10))
 records.sort(key=lambda r:r['B']);keys=[r['B'] for r in records]
 def source(i):return records[max(0,bisect.bisect_right(keys,i)-1)]
 refs=collections.defaultdict(list);initial=[];addresses=[]
 for i in range(len(code)//8):
  op,reg,off,imm=struct.unpack_from('<BBhi',code,i*8);cl=op&7
  if cl==1 and reg>>4==10 or cl in (2,3) and reg&15==10:
   width={0:4,8:2,16:1,24:8}[op&24];r=dict(B=i,opcode=op,offset=off,width=width,access='read' if cl==1 else 'write',source=source(i))
   refs[off].append(r)
   if i<200 and source(i)['line']==records[0]['line']:initial.append(r)
  if op==0xbf and reg>>4==10:addresses.append(dict(B=i,register=reg&15,next=struct.unpack_from('<BBhi',code,(i+1)*8)))
 footprint=set()
 for off,rr in refs.items():
  for r in rr:footprint.update(range(off,off+r['width']))
 details=[]
 for off,rr in sorted(refs.items()):
  details.append(dict(offset=off,widths=sorted({r['width'] for r in rr}),reads=sum(r['access']=='read' for r in rr),writes=sum(r['access']=='write' for r in rr),first=rr[0],last=rr[-1]))
 out=dict(task=task,commit=commit,object=str(p),slots=len(code)//8,frame=-min(refs),direct_access_bytes=len(footprint),offsets=len(refs),entry_initialization=initial,addresses=addresses,offset_details=details)
 (R/(task+'-frame-accesses.json')).write_text(json.dumps(out,indent=2)+'\n')
 print(task,'frame',out['frame'],'offsets',len(refs),'entry stores',len(initial),'init range',min(r['offset'] for r in initial),max(r['offset'] for r in initial),'direct bytes',len(footprint),'address uses',len(addresses))
 print('depth bins:',dict(collections.Counter(((-off-1)//128)*128 for off in footprint)))
 return out

new=analyze('xframe183','c03109b5e370e12afc7da5b7f94e0ab02dfb7d3b')
