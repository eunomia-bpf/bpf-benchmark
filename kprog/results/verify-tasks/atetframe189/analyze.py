from pathlib import Path
import bisect,collections,gzip,hashlib,importlib.util,json,re,sys,tarfile
R=Path('/workspaces/kprog-raw/atetframe189')
archive=R/'atetframe181-diagnostic-result.tar.gz'
out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(archive) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name and m.name not in ('.','..'),m.name
  p=out/m.name
  if p.exists():continue
  with t.extractfile(m) as src,p.open('xb') as dst:
   import shutil
   shutil.copyfileobj(src,dst)
from elftools.elf.elffile import ELFFile
import struct,subprocess
key='arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA'
B=Path('/var/tmp/kprog-tmp/atetframe189/retained.bpf.o')
B.parent.mkdir(parents=True,exist_ok=True)
if not B.exists():
 compressed=Path('/workspaces/kprog-raw/atetframe159/gen')/key/'trusted_arm64.bpf.o.zst'
 with B.open('xb') as f:subprocess.run(['zstd','-dc',str(compressed)],stdout=f,stdin=subprocess.DEVNULL,check=True)
assert hashlib.sha256(B.read_bytes()).hexdigest()=='f1d168750b16f4339db44582ca2209b7e5091f86d16852d748f888abd67994c0'
with B.open('rb') as f:
 e=ELFFile(f);btf=e.get_section_by_name('.BTF').data()
 _,_,_,h,_,_,so,sl=struct.unpack_from('<HBBIIIII',btf);strings=btf[h+so:h+so+sl]
 def name(offset):return strings[offset:strings.index(b'\0',offset)].decode(errors='replace')
 ext=bytearray(e.get_section_by_name('.BTF.ext').data());symbols=e.get_section_by_name('.symtab');rel=e.get_section_by_name('.rel.BTF.ext')
 if rel:
  for r in rel.iter_relocations():
   off=r['r_offset'];v=struct.unpack_from('<I',ext,off)[0];struct.pack_into('<I',ext,off,v+symbols.get_symbol(r['r_info_sym'])['st_value'])
 _,_,_,h,_,_,lo,ll=struct.unpack_from('<HBBIIIII',ext)
 at=h+lo;end=at+ll;size=struct.unpack_from('<I',ext,at)[0];at+=4;mapping=[]
 while at<end:
  sec,count=struct.unpack_from('<II',ext,at);at+=8
  for _ in range(count):
   offset,file,line,col=struct.unpack_from('<IIII',ext,at);at+=size
   if name(sec)=='kprobe/trusted':mapping.append(dict(B=offset//8,file=name(file),text=name(line),line=col>>10,column=col&1023))
mapping.sort(key=lambda x:x['B']);positions=[x['B'] for x in mapping]
def source(n):
 i=bisect.bisect_right(positions,n)-1
 if i<0:return None
 result=dict(mapping[i])
 if result['line']==16377:result['native_pc']='0x1590'
 return result
pat=re.compile(rb'^(\d+): \(([a-f0-9]{2})\) (.*)')
def records():
 pending=b''
 with gzip.open(out/'full-state.log.gz','rb') as f:
  while chunk:=f.read(1<<20):
   stop=b'\x00' in chunk
   chunk=chunk.split(b'\x00',1)[0]
   rows=(pending+chunk).split(b'\n');pending=rows.pop()
   for line in rows:
    m=pat.match(line)
    if m:yield int(m[1]),line.decode(errors='replace')
   if stop:break
  m=pat.match(pending)
  if m:yield int(m[1]),pending.decode(errors='replace')
counts=collections.Counter(n for n,line in records())
top=[n for n,c in counts.most_common(20)]
# Source mappings delimit the restore and eight-byte copy blocks from retained BTF.
focus={}
for n in sorted(counts):
 if 158774<=n<=159600:
  s=source(n)
  if s:focus[n]=s
selected=set(top)|set(focus)
samples={n:[] for n in selected};instructions={};seen={n:set() for n in selected};state_counts={n:collections.Counter() for n in selected}
for n,line in records():
 if n not in selected:continue
 text,*tail=line.split(';',1);instructions.setdefault(n,text.strip())
 if tail:
  state=tail[0].strip()
  state_counts[n][state]+=1
  if state not in seen[n] and len(seen[n])<16:seen[n].add(state);samples[n].append(state)
report={'diagnostic_only':True,'indexed_verdict_unchanged':True,'request':key,'source_commit':'8d967d155b55839fbe226cba08e6d3f8aca956ee','B_sha256':hashlib.sha256(B.read_bytes()).hexdigest(),'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'capture_scope':'retained full-buffer diagnostic; visits describe captured records','top':[],'focused':[]}
for dest,ns in [('top',top),('focused',sorted(focus))]:
 for n in ns:report[dest].append({'B':n,'visits':counts[n],'instruction':instructions.get(n),'source':focus.get(n) or source(n),'sample_states':samples[n],'distinct_state_classes':len(state_counts[n]),'state_records':sum(state_counts[n].values()),'leading_state_classes':[{'state':state,'visits':count} for state,count in state_counts[n].most_common(5)]})
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
(R/'instruction-visits.tsv').write_text('instruction\tvisits\n'+''.join(f'{n}\t{c}\n' for n,c in sorted(counts.items())))
summary={k:v for k,v in report.items() if k not in ('top','focused')}
summary['top']=[{'B':x['B'],'visits':x['visits'],'native_pc':(x['source'] or {}).get('native_pc')} for x in report['top']]
summary['focused_instructions']=len(focus)
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print('captured visits',summary['captured_instruction_visits'],'distinct',summary['distinct_instructions'],'focused',summary['focused_instructions'])
