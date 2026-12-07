from pathlib import Path
from collections import Counter, defaultdict
from elftools.elf.elffile import ELFFile
import bisect,gzip,hashlib,json,re,struct,subprocess
R=Path('/workspaces/kprog-raw/atetframe294')
old=Path('/workspaces/kprog-raw/atetframe291')
obj=next((old/'gen').glob('*/trusted_arm64.bpf.o'))
log=Path(json.loads((old/'load-results.json').read_text())[0]['log'])
source_map=json.loads((old/'source-pc-map.json').read_text())
labels=source_map['labels'];label_lines=[x['line'] for x in labels]
with obj.open('rb') as f:
 e=ELFFile(f); ins=list(struct.iter_unpack('<BBhi',e.get_section_by_name('kprobe/trusted').data()))
 b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(i):return strings[i:strings.index(b'\x00',i)].decode()
 x=e.get_section_by_name('.BTF.ext').data();eh=struct.unpack_from('<HBBIIIIIII',x);p=eh[3]+eh[6];end=p+eh[7];size=struct.unpack_from('<I',x,p)[0];p+=4;infos=[]
 while p<end:
  name,n=struct.unpack_from('<II',x,p);p+=8
  for _ in range(n):
   off,filename,line,col=struct.unpack_from('<IIII',x,p);p+=size
   if string(name)=='kprobe/trusted':
    src=dict(B=off//8,file=string(filename),source=string(line),line=col>>10,column=col&1023)
    if src['file']==source_map['source_file']:
     pos=bisect.bisect_right(label_lines,src['line'])-1
     if pos>=0:src['P']=labels[pos]['P']
    infos.append(src)
infos.sort(key=lambda x:x['B']);positions=[x['B'] for x in infos]
def access(n):
 op,regs,off,imm=ins[n];i=bisect.bisect_right(positions,n)-1
 return dict(B=n,opcode=op,registers=regs,offset=off,immediate=imm,source=infos[i] if i>=0 else None)
visits=Counter();backedge_visits=Counter();samples=defaultdict(list)
with gzip.open(log,'rt',errors='replace') as f:
 for line in f:
  m=re.match(r'^(\d+): \(',line)
  if not m:continue
  n=int(m[1]);visits[n]+=1
  op,regs,off,imm=ins[n]
  if op&7 in (5,6) and op&0xf0 not in (0x80,0x90) and off<0:backedge_visits[n]+=1
  src=access(n)['source'] or {}
  if src.get('P') in ('0x1984','0x1994','0x19b8','0x19c8') and len(samples[str(n)])<4:samples[str(n)].append(line.rstrip())
loop_summary=[]
for lo,hi in [(0x1984,0x1994),(0x19b8,0x19c8)]:
 entries=[]
 for n,v in visits.items():
  item=access(n);pc=int((item['source'] or {}).get('P','0'),16)
  if lo<=pc<=hi:entries.append(dict(**item,visits=v))
 loop_summary.append(dict(native_head=hex(lo),native_end=hex(hi),max_observed_instruction_visits=max((x['visits'] for x in entries),default=0),entries=sorted(entries,key=lambda x:x['B'])))
backedges=[dict(**access(n),observed_visits=v,target_B=n+1+ins[n][2],target_source=access(n+1+ins[n][2])['source']) for n,v in backedge_visits.most_common(10)]
out=dict(request='post-BZEDvA',source_commit=(old/'source-commit.txt').read_text().strip(),object=str(obj),object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),log=str(log),log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(),instruction_records=sum(visits.values()),scope='Instruction visits observed in the retained standard checker log; this log is not a complete state capture.',first_refusal=json.loads((old/'candidate-instruction-evidence.json').read_text())['first_refusal'],most_visited=[dict(**access(n),visits=v) for n,v in visits.most_common(15)],loops=loop_summary,most_visited_backward_branches=backedges,loop_state_samples=dict(samples))
(R/'measured-loop-evidence.json').write_text(json.dumps(out,indent=2)+'\n')
lookup=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',str(obj),str(old/'post-BZEDvA.context.json')],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True)
(R/'indexed-verdict.json').write_text(lookup.stdout)
summary=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',str(log)],stdin=subprocess.DEVNULL,text=True)
(R/'vlog.txt').write_text(summary)
print(summary.strip())
for row in loop_summary:print(row['native_head'],'maximum observed instruction visits:',row['max_observed_instruction_visits'],'B range:',min((x['B'] for x in row['entries']),default=None),max((x['B'] for x in row['entries']),default=None))
for row in backedges[:3]:print('backward branch',row['B'],'P',row['source'].get('P'),'target',row['target_B'],'visits',row['observed_visits'])
