from pathlib import Path
import json,struct,gzip,re,subprocess,io
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/copyhelper/round4');(R/'tag-checker-windows').mkdir(exist_ok=True)
def lineinfo(obj):
 with open(obj,'rb') as f:
  e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);s=b[h[3]+h[6]:h[3]+h[6]+h[7]]
  def name(o):return s[o:s.index(b'\0',o)].decode(errors='replace')
  ext=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',ext);off=h[3]+h[6];end=off+h[7];size=struct.unpack_from('<I',ext,off)[0];off+=4;out=[]
  while off<end:
   sec,count=struct.unpack_from('<II',ext,off);off+=8
   for n in range(count):
    at,file,line,lc=struct.unpack_from('<IIII',ext,off);off+=size
    if name(sec)!='.text':out.append(dict(B=at//8,file=name(file),line=lc>>10,text=name(line),section=name(sec)))
  return out
phases=[R/'tag-more-identity.json'] if (R/'tag-more-identity.json').exists() else [R/'tag-identity.json']
records=[x for p in phases for x in json.loads(p.read_text())['records']]
records=[x for x in records if x.get('status')]
logs=list(dict.fromkeys(x['log'] for x in records if x.get('log')))
if not logs:raise SystemExit('no completed verdicts')
if logs:
 with (R/'tag-vlog.tsv').open('w') as f:subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*logs],stdout=f,check=True,stdin=subprocess.DEVNULL)
summary={l.split('\t')[0]:l.rstrip().split('\t')[1:] for l in (R/'tag-vlog.tsv').read_text().splitlines()};mappings=[]
for x in records:
 log=x.get('log')
 if not log:continue
 info=summary[log];x.update(B_index=info[1],checker_message=info[2],processed=info[3],stack=info[4]);text=gzip.open(log,'rt',errors='replace').read() if log.endswith('.gz') else Path(log).read_text(errors='replace');lines=text.splitlines()
 if x['status']=='accepted':continue
 at=int(info[1][1:]) if info[1]!='B-' else None
 embedded=[re.match(r'^(\d+): .*?(BPF program is too large\. Processed \d+ insn)',l) for l in lines]
 embedded=[m for m in embedded if m]
 if embedded:
  m=embedded[-1];at=int(m.group(1));x.update(vlog_B_index=info[1],B_index='B'+m.group(1),checker_message=m.group(2),index_evidence='capacity message follows the instruction on the same line')
 if at is not None:
  hits=[n for n,l in enumerate(lines) if re.match(r'^'+str(at)+r': \(',l)];n=hits[-1] if hits else len(lines)-1
 else:n=len(lines)-1
 window='\n'.join(lines[max(0,n-30):min(len(lines),n+14)])
 (R/'tag-checker-windows'/(x['post']+'.txt')).write_text(window+'\n')
 mapping=lineinfo(x['B']);near=[v for v in mapping if at is not None and at-24<=v['B']<=at+24]
 mappings.append(dict(post=x['post'],B_index=x['B_index'],source=near))
(R/'tag-source-windows.json').write_text(json.dumps(mappings,indent=2)+'\n');(R/'tag-programs.json').write_text(json.dumps(records,indent=2)+'\n')
print('summarized',len(records),'verdicts; refused source windows',len(mappings))
