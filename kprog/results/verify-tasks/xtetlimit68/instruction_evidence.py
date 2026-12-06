import json,gzip,re,struct,hashlib
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xtetlimit68');G=next((R/'gen').glob('*/trusted_x86.bpf.o'))
with G.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();x=e.get_section_by_name('.BTF.ext').data();code=e.get_section_by_name('kprobe/trusted').data()
h=struct.unpack_from('<I',b,4)[0];so,sl=struct.unpack_from('<II',b,16);strings=b[h+so:h+so+sl]
def string(off):return strings[off:strings.index(0,off)].decode(errors='replace')
xh=struct.unpack_from('<I',x,4)[0];lo,ll=struct.unpack_from('<II',x,16);area=x[xh+lo:xh+lo+ll];size=struct.unpack_from('<I',area)[0];at=4;rows=[]
while at<len(area):
 name,count=struct.unpack_from('<II',area,at);at+=8
 for j in range(count):
  off,filename,line,num=struct.unpack_from('<IIII',area,at);at+=size
  if string(name)=='kprobe/trusted' and off<=36680*8:
   rows.append(dict(B=off//8,file=string(filename),line=string(line),source_line=num>>10,column=num&1023))
log=next((R/'load').glob('*.log.gz'));lines=gzip.open(log,'rt').read().splitlines();at=next(n for n,l in enumerate(lines) if l.startswith('36680:'))
report=dict(B=36680,source_commit=json.loads((G.parent/'gen.json').read_text())['source_commit'],B_sha256=hashlib.sha256(G.read_bytes()).hexdigest(),verdict='refused',processed=16777217,reason='processing limit',frame_bytes=504,rounded_frame_bytes=512,instruction_bytes=code[36680*8:36681*8].hex(),checker_instruction=lines[at],preceding_checker_instructions=lines[max(0,at-2):at],source_records=rows[-4:])
(R/'new-instruction-evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ['B','verdict','processed','frame_bytes']}))
print('source coordinates',[(x['B'],x['source_line'],x['column']) for x in rows[-4:]])
