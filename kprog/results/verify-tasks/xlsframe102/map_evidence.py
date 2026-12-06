from pathlib import Path
from elftools.elf.elffile import ELFFile
import json,struct,sys,re,bisect
W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe102');sys.path.insert(0,str(W/'kprog/x86'))
import trusted_specializer as t
B=Path(sys.argv[1]);summary=Path(sys.argv[2]);dest=Path(sys.argv[3]);old=len(sys.argv)>4
if old:
 import x86_word_copy
 x86_word_copy.lower_word_copies=lambda text,*a,**kw:text
ins,functions,end,rodata=t.gen.parse_native_linked_program('trusted_x86',B.parent)
ctx=json.loads(Path('/workspaces/kprog-raw/xlsframe93/context.json').read_text())
s=t.gen.render_program('trusted_x86',ins,functions,kind=t.context_kind(2),exit_addr=end,rodata16=rodata,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in ctx['maps']])
s=t.x86_affine_ranges(s,[ins,*functions.values()],isa=t.gen)
s=s.replace('\nx86_l_','\n'+'\n'.join(t.x86_range_identity_declarations())+'x86_l_',1)
lines=s.splitlines();native='';P={}
for n,l in enumerate(lines,1):
 if '/* 0x' in l:native=l.strip()
 P[n]=native
with B.open('rb') as f:
 e=ELFFile(f);bt=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data()
 hdr=struct.unpack_from('<I',bt,4)[0];off,size=struct.unpack_from('<II',bt,16);strings=bt[hdr+off:hdr+off+size]
 def string(at):return strings[at:strings.index(b'\0',at)].decode(errors='replace')
 eh=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);data=ext[eh+lo:eh+lo+ll];rec=struct.unpack_from('<I',data)[0];pos=4;records={}
 while pos<len(data):
  sec,num=struct.unpack_from('<II',data,pos);pos+=8;name=string(sec);rows=[]
  for _ in range(num):
   at,fn,src,line=struct.unpack_from('<IIII',data,pos);pos+=rec;rows.append((at//8,line>>10,string(src)))
  records[name]=rows
 targets={};frames=[]
 for sec in e.iter_sections():
  if not sec['sh_flags']&4:continue
  d=sec.data();deep=0;access=[]
  for n in range(0,len(d),8):
   op,rs,off,imm=struct.unpack_from('<BBhi',d,n);dst=rs&15;src=rs>>4
   if op&7 in (1,2,3) and (src==10 if op&7==1 else dst==10):
    if -off>deep:deep=-off;access=[]
    if -off==deep and len(access)<5:access.append(n//8)
  frames.append(dict(section=sec.name,depth=deep,rounded=(deep+31)//32*32))
  targets[sec.name]=access
 m=re.search(r'\tB(\d+)\t',summary.read_text() if summary.exists() else '')
 if m:targets.setdefault('kprobe/trusted',[]).extend([385640,385653,385654,int(m[1])])
 evidence=[]
 for sec,values in targets.items():
  rows=records.get(sec,[]);indices=[r[0] for r in rows]
  for n in values:
   idx=bisect.bisect_right(indices,n)-1
   if idx<0:continue
   at,line,source=rows[idx];match=0<line<=len(lines) and lines[line-1].strip()==source.strip()
   evidence.append(dict(section=sec,B=n,BTF_B=at,line=line,source=source,P=P.get(line) if match else None,source_line_matches=match))
dest.write_text(json.dumps(dict(object=str(B),frames=frames,rounded_chain=sum(f['rounded'] for f in frames),mapping=evidence),indent=2)+'\n')
print(json.dumps(dict(frame_chain=sum(f['rounded'] for f in frames),mapped=len(evidence),matched=sum(x['source_line_matches'] for x in evidence))))
