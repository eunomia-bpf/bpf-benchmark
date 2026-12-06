from pathlib import Path
from collections import Counter,defaultdict
import tarfile,hashlib,json,re,gzip,bisect,struct,subprocess
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe222');archive=R/'atetframe222-001-result.tar.gz';out=R/'results';out.mkdir(exist_ok=True)
with tarfile.open(archive) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name and m.name not in ('.','..')
  with t.extractfile(m) as src,(out/m.name).open('wb') as dst:
   import shutil;shutil.copyfileobj(src,dst)
identity=json.loads((out/'identity.json').read_text())
for n,h in identity['files'].items():assert hashlib.sha256((out/n).read_bytes()).hexdigest()==h,n
obj=Path('/workspaces/kprog-raw/atetframe210/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o')
assert hashlib.sha256(obj.read_bytes()).hexdigest()==identity['object_sha256']
assert identity['image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
if not identity['script_status_zero']:
 (R/'diagnostic-error.json').write_text(json.dumps(identity,indent=2)+'\n');raise SystemExit('Diagnostic setup failed; inspect diagnostic-guest.log before any load')
trace=json.loads((out/'trace-counts.json').read_text())
assert trace['lost_event_markers']==0,trace['lost_event_markers']
assert trace['trailing_bytes']==0,trace['trailing_bytes']
stats=(out/'trace-buffer-stats.txt').read_text()
for name,value in re.findall(r'^(overrun|commit overrun|dropped events):\s*(\d+)',stats,re.M):assert int(value)==0,(name,value)
counts_by_caller={int(c):Counter({int(n):v for n,v in ns.items()}) for c,ns in trace['callers'].items()}
totals=Counter({c:sum(ns.values()) for c,ns in counts_by_caller.items()});drops=0
assert totals,'No instruction counter entries'
symbols=[]
with gzip.open(out/'kallsyms.txt.gz','rt') as f:
 for l in f:
  a=l.split()
  if len(a)>=3:symbols.append((int(a[0],16),a[2]))
symbols.sort();sp=[a for a,n in symbols]
def symbol(addr):
 i=bisect.bisect_right(sp,addr)-1
 return dict(name=symbols[i][1],offset=addr-symbols[i][0])
anchors=json.loads(Path('/workspaces/kprog-raw/atetframe210/source-line-anchors.json').read_text())['anchors'];anchors=sorted((int(k),int(re.search(r'arm64_l_([a-f0-9]+)',v)[1],16)) for k,v in anchors.items());ap=[k for k,v in anchors]
with obj.open('rb') as f:
 e=ELFFile(f);code=e.get_section_by_name('kprobe/trusted').data();b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);ss=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(i):return ss[i:ss.index(b'\0',i)].decode()
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;rows=[]
 while p<end:
  name,n=struct.unpack_from('<II',x,p);p+=8
  for _ in range(n):
   off,fn,line,lc=struct.unpack_from('<IIII',x,p);p+=size
   if string(name)=='kprobe/trusted':rows.append(dict(B=off//8,file=string(fn),line=lc>>10,source=string(line)))
 rows.sort(key=lambda r:r['B']);positions=[r['B'] for r in rows]
def location(n):
 row=dict(rows[bisect.bisect_right(positions,n)-1]);i=bisect.bisect_right(ap,row['line'])-1
 row['P']=hex(anchors[i][1]) if i>=0 else None
 return row
caller=totals.most_common(1)[0][0];counts=counts_by_caller[caller];groups=Counter();top=[]
for n,c in counts.items():
 assert 0<=n<len(code)//8,(n,len(code)//8)
 groups[location(n)['P']]+=c
for n,c in counts.most_common(24):top.append(dict(B=n,visits=c,location=location(n),encoding=code[n*8:(n+1)*8].hex()))
summary=dict(request='post-BZEDvA',diagnostic_only=True,source_commit=identity['source_commit'],object_sha256=identity['object_sha256'],image_sha256=identity['image_sha256'],coverage='verbose_linfo calls throughout one complete diagnostic load; main instruction-print caller grouped separately; pruned states return before the print call',trace_drops=drops,callers=[dict(caller=hex(c),symbol=symbol(c),visits=v,distinct_instructions=len(counts_by_caller[c])) for c,v in totals.most_common()],selected_caller=hex(caller),selected_symbol=symbol(caller),captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),top_instructions=top,top_native_groups=[dict(P=p,visits=c) for p,c in groups.most_common(24)])
(R/'diagnostic-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
(R/'instruction-counts.json').write_text(json.dumps({str(n):c for n,c in counts.items()})+'\n')
logs=list(out.glob('*post-BZEDvA.log.gz'));assert len(logs)==1
p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',str(logs[0])],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True);(R/'vlog.txt').write_text(p.stdout)
print('Diagnostic counters:',summary['captured_instruction_visits'],'visits;',summary['distinct_instructions'],'instructions; drops',drops)
print('Leading groups:',summary['top_native_groups'][:4])
print(p.stdout.strip())
(R/'analysis.done').write_text('complete\n')
