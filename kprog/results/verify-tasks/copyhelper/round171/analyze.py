"""Summarize the named generated objects and their retained load decisions."""
import gzip,hashlib,json,re,subprocess,sys
from pathlib import Path
raw=Path('/workspaces/kprog-raw/copyhelper171')
tools=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
summary=[]
for p in sorted((raw/'gen').glob('*/gen.json')):
 d=json.loads(p.read_text());key=p.parent.name
 row=dict(request=key,generation=d.get('status'),source=d.get('source_commit'),seconds=d.get('seconds'))
 obj=p.parent/'trusted_x86.bpf.o'
 if obj.exists():row['object_sha256']=hashlib.sha256(obj.read_bytes()).hexdigest()
 for ext in ['frames.json','context.json','claim.txt','bsame.txt']:
  q=raw/'loads'/(key+'.'+ext)
  if q.exists():row[ext]=json.loads(q.read_text()) if ext.endswith('.json') else q.read_text().strip()
 summary.append(row)
logs=sorted((raw/'loads').glob('loads-*/*.log.gz'))
if logs:
 result=subprocess.run([sys.executable,str(tools/'vlog.py'),*[str(p) for p in logs]],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
 (raw/'vlog.txt').write_text(result.stdout)
for log in logs:
 lines=gzip.open(log,'rt',errors='replace').read().splitlines()
 obj=log.with_suffix('').with_suffix('.json')
 verdict=json.loads(obj.read_text()).get('status') if obj.exists() else None
 processed=next((int(m[1]) for line in lines if (m:=re.search(r'processed (\d+) insns',line))),None)
 # Keep a bounded instruction excerpt in the receipt, and display only its index.
 refusal=next((i for i,line in enumerate(lines) if 'invalid access to ' in line or 'R1 max value is outside' in line or 'unbounded memory access' in line or 'too many states' in line or 'BPF program is too large' in line),None)
 evidence=dict(log=str(log),sha256=hashlib.sha256(log.read_bytes()).hexdigest(),verdict=verdict,processed=processed)
 if refusal is not None:
  last=next((re.match(r'^(\d+):',line) for line in reversed(lines[:refusal]) if re.match(r'^(\d+):',line)),None)
  evidence.update(B=int(last[1]) if last else None,instructions=lines[max(0,refusal-8):refusal+2])
 (raw/(log.stem+'.instruction-evidence.json')).write_text(json.dumps(evidence,indent=2)+'\n')
 print(json.dumps({k:evidence.get(k) for k in ['verdict','processed','B']}))
(raw/'generation-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
for p in sorted((raw/'loads').glob('load-decisions-*.json')):
 print(json.dumps([dict(request=d['request'],status=d['status']) for d in json.loads(p.read_text())]))
