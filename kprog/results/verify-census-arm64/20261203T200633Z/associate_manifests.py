from pathlib import Path
import json,hashlib,subprocess
R=Path('/workspaces/kprog-raw/acensus2/acensus23');I=json.loads((R/'known-issues.json').read_text());K=json.loads((R/'known.json').read_text());done=[]
def data(p):return p.read_bytes() if p.exists() else subprocess.check_output(['zstd','-dcq',str(p)+'.zst'],stdin=subprocess.DEVNULL)
for k,issue in I.items():
 v=issue['latest'];lp=Path(v['log']);phase=lp.parent.name.removesuffix('-verdicts');p=lp.parent.parent/(phase+'-manifest.json')
 if not p.exists():continue
 m=json.loads(p.read_text());hashes=m.get('sha256',{});os=[n for n in hashes if '/'+k+'/' in n and n.endswith('/trusted_arm64.bpf.o')]
 if len(os)!=1:continue
 o=Path(os[0]);gp=o.with_name('gen.json')
 if not (o.exists() or Path(str(o)+'.zst').exists()) or not gp.exists():continue
 assert hashlib.sha256(data(o)).hexdigest()==hashes[str(o)]
 if str(gp) in hashes:assert hashlib.sha256(gp.read_bytes()).hexdigest()==hashes[str(gp)]
 g=json.loads(gp.read_text());K[k].append(dict(obj=str(o),generation=g,status=v['status'],log=v['log'],origin=str(p),mtime=v['mtime'],B_sha256=hashes[str(o)]));done.append(k)
for k in done:del I[k]
(R/'known.json').write_text(json.dumps(K,indent=2)+'\n');(R/'known-issues.json').write_text(json.dumps(I,indent=2)+'\n');print('manifest associated',[k.split('-post-')[-1] for k in done],'remaining',[k.split('-post-')[-1] for k in I])
