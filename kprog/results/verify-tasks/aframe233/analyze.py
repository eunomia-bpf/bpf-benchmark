from pathlib import Path
import collections,re,gzip,tarfile,json,struct,bisect,hashlib
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/aframe233');D=R/'diagnostic';D.mkdir(exist_ok=True)
with tarfile.open(R/'aframe233-diagnostic-result.tar.gz') as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  with (D/m.name).open('wb') as f:
   import shutil
   shutil.copyfileobj(t.extractfile(m),f)
intent=json.loads((R/'diagnostic-intent.json').read_text());identity=json.loads((D/'identity.json').read_text());assert identity['B_sha256']==intent['B_sha256'];assert identity['source_commit']==intent['source_commit']
assert identity['Image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
assert identity['verify_b_sha256']==hashlib.sha256(Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest()
counts=collections.Counter();pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');instructions={};summaries=[]
with gzip.open(D/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;instructions.setdefault(n,line.split(';')[0].strip())
  if line.startswith(('BPF program is','processed ','stack depth ')):summaries.append(line.strip())
with open(intent['B'],'rb') as f:
 e=ELFFile(f);bt=e.get_section_by_name('.BTF').data();ex=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIII',bt);ss=bt[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return ss[i:ss.index(b'\0',i)].decode(errors='replace')
 h=struct.unpack_from('<HBBIIIII',ex);a=h[3]+h[6];z=a+h[7];n=struct.unpack_from('<I',ex,a)[0];a+=4;lines={}
 while a<z:
  sec,c=struct.unpack_from('<II',ex,a);a+=8;rows=[]
  for _ in range(c):
   off,fi,tx,lc=struct.unpack_from('<IIII',ex,a);a+=n;rows.append((off//8,st(fi),st(tx),lc>>10))
  lines[st(sec)]=rows
 root=next(sec for sec in lines if sec!='.text');base=e.get_section_by_name(root).data_size//8
 groups=collections.Counter();sites=collections.defaultdict(list);mapping={}
 for b,c in counts.items():
  sec='.text' if b>=base else root;offset=b-base if b>=base else b;rows=lines[sec];i=bisect.bisect_right([r[0] for r in rows],offset)-1
  if i<0:continue
  _,file,text,line=rows[i];key=(file,line,text);groups[key]+=c;sites[key].append((b,c));mapping[b]={'file':file,'line':line,'text':text}
report={'diagnostic_only':True,'indexed_verdict_unchanged':True,'identity':identity,'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'root_instructions':base,'helper_visits':sum(c for b,c in counts.items() if b>=base),'summary':summaries,'top':[{'B':b,'visits':c,'instruction':instructions[b],'mapping':mapping.get(b)} for b,c in counts.most_common(24)],'source_groups':[{'file':k[0],'line':k[1],'text':k[2],'visits':c,'top_sites':sorted(sites[k],key=lambda v:-v[1])[:8]} for k,c in groups.most_common(32)]}
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
(R/'instruction-counts.json').write_text(json.dumps(dict(counts))+'\n')
print('captured',report['captured_instruction_visits'],'distinct',report['distinct_instructions'],'helper',report['helper_visits'])
for v in report['source_groups'][:5]:print(Path(v['file']).name,v['line'],v['visits'],v['text'].strip()[:120])
