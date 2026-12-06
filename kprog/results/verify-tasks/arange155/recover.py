from pathlib import Path
import urllib.request,tarfile,json,hashlib,subprocess
R=Path('/home/yunwei37/kprog-verify/arange154')
O=Path('/home/yunwei37/kprog-verify/arange155');O.mkdir(exist_ok=True,parents=True)
M={}
for name in ['worker.pid','guest.pid']:
 p=R/name
 if p.exists():
  pid=p.read_text().strip();M[name]=pid
  q=Path('/proc')/pid/'cmdline';M[name+'_cmdline']=q.read_bytes().replace(bytes([0]),b' ').decode(errors='replace') if q.exists() else None
for name in ['counters.json','identity.json','trace-stats.txt','arange154-diagnostic-result.tar.gz']:
 p=R/name;M[name]={'bytes':p.stat().st_size} if p.exists() else None
W=Path('/home/yunwei37/kprog-arm64')
WS=Path('/home/yunwei37/kprog-verify/arange152-load/ws')
for name,p in [('B',WS/'kprog-raw/arange152/gen/arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR/trusted_arm64.bpf.o'),('image',W/'Image')]:
 if p.exists():M[name+'_sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
(O/'collection-status.json').write_text(json.dumps(M,indent=2)+'\n')
archive=O/'arange155-recovery-result.tar.gz'
with tarfile.open(archive,'w:gz') as t:
 t.add(O/'collection-status.json',arcname='collection-status.json')
 for name in ['worker.log','guest.log','counter.log','counters.json','identity.json','event-format.txt','trace-stats.txt','arange154-diagnostic-result.tar.gz']:
  p=R/name
  if p.is_file():t.add(p,arcname=name,recursive=False)
with archive.open('rb') as f:
 q=urllib.request.Request('http://10.42.1.20:19855/'+archive.name,data=f.read(),method='POST')
 assert urllib.request.urlopen(q,timeout=240).status==200
print(json.dumps(M,separators=(',',':')))
