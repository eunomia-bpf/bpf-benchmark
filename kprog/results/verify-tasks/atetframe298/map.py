from pathlib import Path
import bisect,collections,gzip,json,re,struct,subprocess
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe298')
CO=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
if not (R/'load-results.json').exists():
 (R/'measured-result.json').write_text(json.dumps(dict(loads=0,detail='Comparison or shared index retained the existing verdict; see pipeline state.'),indent=2)+'\n')
 raise SystemExit(0)
rec=json.loads((R/'load-results.json').read_text())[0]
evidence=dict(loads=1,verdict=rec['status'],source_commit=rec['source_commit'])
full=Path(rec['log'])
if full.exists():
 tail=collections.deque(maxlen=16)
 with gzip.open(full,'rt',errors='replace') as f:
  for line in f:tail.append(line)
 (R/'verdict-tail.log').write_text(''.join(tail))
 v=subprocess.run(['python3',str(CO/'tools/vlog.py'),str(R/'verdict-tail.log')],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True)
 (R/'verdict-tail-vlog.txt').write_text(v.stdout)
 for line in tail:
  m=re.match(r'processed (\d+) insns',line)
  if m:evidence['processed']=int(m[1])
  m=re.match(r'stack depth (\d+)',line)
  if m:evidence['stack_bytes']=int(m[1])
  m=re.match(r'(\d+): \(',line)
  if m:evidence['last_instruction']=int(m[1])
 if 'last_instruction' in evidence:
  with open(rec['B'],'rb') as f:
   elf=ELFFile(f);b=elf.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b)
   strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
   def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
   x=elf.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x)
   pos=h[3]+h[6];end=pos+h[7];size=struct.unpack_from('<I',x,pos)[0];pos+=4;rows=[]
   while pos<end:
    name,num=struct.unpack_from('<II',x,pos);pos+=8
    for _ in range(num):
     off,file,line,col=struct.unpack_from('<IIII',x,pos);pos+=size
     if st(name)=='kprobe/trusted':rows.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
   if rows:
    row=rows[bisect.bisect_right([v['B'] for v in rows],evidence['last_instruction'])-1];evidence['location']=row
    source=Path(row['file'])
    if source.suffix=='.c':
     source=Path('/var/tmp/kprog-tmp/atetframe283/candidate.bpf.c')
     current={};lines=source.read_text().splitlines()
     for i,line in enumerate(lines,1):
      m=re.search(r'/\* (0x[0-9a-f]+): (.*?) \*/',line)
      if m:current=dict(P=m[1],native=m[2])
      if i==row['line']:
       evidence['preceding_native_location']=current
       following=next((l.strip() for l in lines[i-1:] if re.match(r'arm64_l_',l)),None)
       evidence['following_native_label']=following
       break
(R/'measured-result.json').write_text(json.dumps(evidence,indent=2)+'\n')
print(json.dumps(evidence,sort_keys=True))
