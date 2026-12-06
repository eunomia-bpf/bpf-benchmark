from pathlib import Path
from collections import Counter,defaultdict
from elftools.elf.elffile import ELFFile
import tarfile,io,hashlib,json,re,gzip,bisect,struct,subprocess
R=Path('/workspaces/kprog-raw/atetframe227');D=R/'diagnostic';D.mkdir(exist_ok=True)
archives=list(R.glob('atetframe227-*-result.tar.gz'));assert len(archives)==1
with tarfile.open(archives[0]) as t:
 for m in t:
  assert m.isfile() and Path(m.name).name==m.name
  (D/m.name).write_bytes(t.extractfile(m).read())
if not (D/'identity.json').exists():
 (R/'diagnostic-summary.json').write_text(json.dumps({'full_run_coverage_validated':False,'outcome':'worker error; inspect diagnostic/worker.error and guest.log'},indent=2)+'\n')
 raise SystemExit('worker error preserved')
identity=json.loads((D/'identity.json').read_text());scope=json.loads((R/'scope.json').read_text())
assert identity['B_sha256']==scope['B_sha256'] and identity['source_commit']==scope['source_commit']
assert identity['image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
with tarfile.open('/workspaces/kprog-raw/atetframe222/baseline-input.tar.gz') as t:obj=t.extractfile(scope['B_member']).read()
assert hashlib.sha256(obj).hexdigest()==identity['B_sha256']
e=ELFFile(io.BytesIO(obj));b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);ss=b[h[3]+h[6]:h[3]+h[6]+h[7]]
def string(i):return ss[i:ss.index(b'\0',i)].decode()
x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;rows=[]
while p<end:
 name,n=struct.unpack_from('<II',x,p);p+=8
 for _ in range(n):
  off,fn,line,lc=struct.unpack_from('<IIII',x,p);p+=size
  if string(name)=='kprobe/trusted':rows.append(dict(B=off//8,file=string(fn),line=lc>>10,text=string(line)))
rows.sort(key=lambda r:r['B']);positions=[r['B'] for r in rows]
anchors=json.loads(Path('/workspaces/kprog-raw/atetframe210/source-line-anchors.json').read_text())['anchors'];anchors=sorted((int(k),int(re.search(r'arm64_l_([a-f0-9]+)',v)[1],16)) for k,v in anchors.items());ap=[k for k,v in anchors]
def location(n):
 i=bisect.bisect_right(positions,n)-1
 row=dict(rows[i]) if i>=0 else {'B':n,'file':'unmapped','line':0,'text':''}
 j=bisect.bisect_right(ap,row['line'])-1;row['P']=hex(anchors[j][1]) if j>=0 else None
 return row
c=json.loads((D/'counters.json').read_text()) if (D/'counters.json').exists() else {};counts={int(k):v for k,v in c.get('counts',{}).items()};slots=scope['sections'][1][1]
assert all(0<=b<slots for b in counts)
groups=Counter();native=Counter();sites=defaultdict(list)
for b,n in counts.items():
 m=location(b);k=(m['file'],m['line'],m['text'],m['P']);groups[k]+=n;native[m['P']]+=n;sites[k].append((b,n))
valid=identity.get('coverage_ok',False) and sum(counts.values())==16777217
report={'identity':identity,'full_run_coverage_validated':valid,'counted_visits':sum(counts.values()),'distinct':len(counts),'instruction_slots':slots,'zero_visit_slots':slots-len(counts),'sequence':{k:c.get(k) for k in ['sequence_gaps','first_sequence','last_sequence']},'terminal_limit_entry':231568,'terminal_mapping':location(231568),'top':[dict(B=b,visits=n,mapping=location(b)) for b,n in sorted(counts.items(),key=lambda x:-x[1])[:24]],'source_groups':[dict(file=k[0],line=k[1],text=k[2],P=k[3],visits=n,sites=sorted(sites[k],key=lambda x:-x[1])[:12]) for k,n in groups.most_common(32)],'top_native_groups':[dict(P=p,visits=n) for p,n in native.most_common(24)]}
for name in ['instruction-evidence.json','diagnostic-summary.json']:(R/name).write_text(json.dumps(report,indent=2)+'\n')
with gzip.open(R/'instruction-counts.json.gz','wt') as f:json.dump({str(b):counts.get(b,0) for b in range(slots)},f)
logs=list(D.glob('*post-BZEDvA.log.gz'))
with (R/'vlog.txt').open('w') as f:
 if logs:subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',str(logs[0])],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,check=True)
print('coverage',valid,'visits',sum(counts.values()),'distinct',len(counts))
for g in report['top_native_groups'][:5]:print(g)
