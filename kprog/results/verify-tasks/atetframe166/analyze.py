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
B=base/'candidate-gen'/key/'trusted_arm64.bpf.o'
assert hashlib.sha256(B.read_bytes()).hexdigest()=='74aff14ef56b3dcfdbd88b5dff40978b92f6121c364c6cc561d35a040c965519'
line_map=json.loads((base/'generated-line-map.json').read_text())['anchors']
anchors=sorted((int(n),int(v,16)) for n,v in line_map.items());lines=[n for n,v in anchors]
def source(n):
 s=mapper.source_line(B,n)
 if s:
  i=bisect.bisect_right(lines,s['line'])-1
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
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
(R/'instruction-visits.tsv').write_text('instruction\tvisits\n'+''.join(f'{n}\t{c}\n' for n,c in sorted(counts.items())))
summary={k:v for k,v in report.items() if k not in ('top','focused')}
summary['top']=[{'B':x['B'],'visits':x['visits'],'native_pc':(x['source'] or {}).get('native_pc')} for x in report['top']]
summary['focused_instructions']=len(focus)
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary))
