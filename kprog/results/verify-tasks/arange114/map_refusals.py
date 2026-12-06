from pathlib import Path
import bisect,gzip,json,re,struct
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/arange113')
N=json.loads(Path('/workspaces/kprog-raw/arange112/native-source-map.json').read_text())
out=[]
for phase in ['arange113-001','arange113-002']:
 for x in json.loads((R/(phase+'-verdicts.json')).read_text()):
  if not x.get('verdict'):continue
  key=x['request'];B=R/'gen'/key/'trusted_arm64.bpf.o'
  e=ELFFile(B.open('rb'));btf=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data()
  h=struct.unpack_from('<HBBIIIII',btf);strings=btf[h[3]+h[6]:h[3]+h[6]+h[7]]
  def s(o):return strings[o:strings.index(b'\0',o)].decode(errors='replace')
  hx=struct.unpack_from('<HBBIIIII',ext);pos=hx[3]+hx[6];end=pos+hx[7];size=struct.unpack_from('<I',ext,pos)[0];pos+=4;rows=[]
  while pos<end:
   sec,n=struct.unpack_from('<II',ext,pos);pos+=8
   for _ in range(n):
    off,file,line,num=struct.unpack_from('<IIII',ext,pos);pos+=size
    if s(sec)=='kprobe/trusted':rows.append(dict(B=off//8,line=s(line),line_number=num>>10))
  log=gzip.open(x['log'],'rt',errors='replace').read();ref=re.search(r'^(\d+): (.*BPF program is too large\. Processed (\d+) insn)',log,re.M);assert ref
  idx=int(ref[1]);i=bisect.bisect_right([r['B'] for r in rows],idx)-1
  near=[]
  for row in rows[max(0,i-4):i+5]:near.append(dict(**row,native_candidates=N.get(row['line'].strip(),[])))
  stat=re.search(r'^processed .*$',log,re.M)[0]
  r=dict(request=key,source_commit=x['source_commit'],object=str(B),verdict=x['verdict'],log=x['log'],first_refusal_B=idx,message=ref[2],processed=int(ref[3]),statistics=stat,source=rows[i],nearby_source=near,index_key=x['index']['key'])
  out.append(r)
  print(key.rsplit('-',1)[-1],x['verdict'],'B'+str(idx),'processed='+ref[3],'generated line='+str(rows[i]['line_number']))
Path('/workspaces/kprog-raw/arange114/instruction-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
