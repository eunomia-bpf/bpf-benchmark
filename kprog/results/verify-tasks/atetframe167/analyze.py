from pathlib import Path
import bisect,collections,gzip,hashlib,importlib.util,json,re,sys,tarfile
R=Path('/workspaces/kprog-raw/atetframe166')
archive=R/'atetframe166-diagnostic-result.tar.gz'
out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(archive) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name and m.name not in ('.','..'),m.name
  p=out/m.name
  if p.exists():continue
  with t.extractfile(m) as src,p.open('xb') as dst:
   import shutil
   shutil.copyfileobj(src,dst)
spec=importlib.util.spec_from_file_location('retained_map','/workspaces/kprog-raw/atetframe161/map_btf.py')
mapper=importlib.util.module_from_spec(spec);spec.loader.exec_module(mapper)
base=Path('/workspaces/kprog-raw/atetframe161')
key='arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ'
B=Path('/workspaces/kprog-raw/atetframe167/retained.bpf.o')
assert hashlib.sha256(B.read_bytes()).hexdigest()=='74aff14ef56b3dcfdbd88b5dff40978b92f6121c364c6cc561d35a040c965519'
line_map=json.loads((base/'generated-line-map.json').read_text())['anchors']
anchors=sorted((int(n),int(v,16)) for n,v in line_map.items());lines=[n for n,v in anchors]
from elftools.elf.elffile import ELFFile
import struct
with B.open('rb') as f:
 e=ELFFile(f);btf=e.get_section_by_name('.BTF').data()
 _,_,_,h,_,_,so,sl=struct.unpack_from('<HBBIIIII',btf);strings=btf[h+so:h+so+sl]
 def name(offset):return strings[offset:strings.index(b'\0',offset)].decode(errors='replace')
 ext=bytearray(e.get_section_by_name('.BTF.ext').data());symbols=e.get_section_by_name('.symtab');rel=e.get_section_by_name('.rel.BTF.ext')
 if rel:
  for r in rel.iter_relocations():
   off=r['r_offset'];v=struct.unpack_from('<I',ext,off)[0];struct.pack_into('<I',ext,off,v+symbols.get_symbol(r['r_info_sym'])['st_value'])
 _,_,_,h,_,_,lo,ll=struct.unpack_from('<HBBIIIII',ext);at=h+lo;end=at+ll;size=struct.unpack_from('<I',ext,at)[0];at+=4;matches=[]
 while at<end:
  sec,count=struct.unpack_from('<II',ext,at);at+=8
  for _ in range(count):
   offset,file,line,col=struct.unpack_from('<IIII',ext,at);at+=size
   if name(sec)!='.text':matches.append(dict(section=name(sec),instruction=offset//8,file=name(file),source=name(line),line=col>>10,column=col&1023))
matches.sort(key=lambda x:x['instruction']);positions=[x['instruction'] for x in matches]
def source(n):
 i=bisect.bisect_right(positions,n)-1
 if i<0:return None
 s=dict(matches[i]);i=bisect.bisect_right(lines,s['line'])-1
 if i>=0:s['native_pc']=hex(anchors[i][1])
 return s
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
 if 114500<=n<=115200 or 119800<=n<=120300:
  s=source(n)
  if s and 0x1920<=int(s.get('native_pc','0'),16)<=0x1940:focus[n]=s
selected=set(top)|set(focus)
samples={n:[] for n in selected};instructions={};seen={n:set() for n in selected}
for n,line in records():
 if n not in selected:continue
 text,*tail=line.split(';',1);instructions.setdefault(n,text.strip())
 if tail:
  state=tail[0].strip()
  if state not in seen[n] and len(seen[n])<16:seen[n].add(state);samples[n].append(state)
report={'diagnostic_only':True,'indexed_verdict_unchanged':True,'request':key,'source_commit':'a48f8cc47c4838a32fabc4bc5ece1144ecec7c50','B_sha256':hashlib.sha256(B.read_bytes()).hexdigest(),'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'capture_scope':'retained full-buffer diagnostic; visits describe captured records','top':[],'focused':[]}
for dest,ns in [('top',top),('focused',sorted(focus))]:
 for n in ns:report[dest].append({'B':n,'visits':counts[n],'instruction':instructions.get(n),'source':focus.get(n) or source(n),'sample_states':samples[n]})
(Path('/workspaces/kprog-raw/atetframe167')/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
(Path('/workspaces/kprog-raw/atetframe167')/'instruction-visits.tsv').write_text('instruction\tvisits\n'+''.join(f'{n}\t{c}\n' for n,c in sorted(counts.items())))
summary={k:v for k,v in report.items() if k not in ('top','focused')}
summary['top']=[{'B':x['B'],'visits':x['visits'],'native_pc':(x['source'] or {}).get('native_pc')} for x in report['top']]
summary['focused_instructions']=len(focus)
(Path('/workspaces/kprog-raw/atetframe167')/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary))
