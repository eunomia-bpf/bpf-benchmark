from pathlib import Path
import json,os
p=Path('/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall10/pointer-consistent')
b=p.parent.parent/'vfsmall8'
for key,producer in json.loads((b/'aliases.json').read_text()).items():
 if key==producer:continue
 dst=p/'gen'/key;src=p/'gen'/producer;dst.mkdir(parents=True,exist_ok=True)
 for name in ['trusted_x86.bpf.o','trusted_x86.proof.o','gen.json','provenance.json']:
  if not (dst/name).exists():os.link(src/name,dst/name)
 a=json.loads((src/'artifacts.json').read_text());a['simulator_object']=str(dst/'trusted_x86.bpf.o');a['native_proof_object']=str(dst/'trusted_x86.proof.o')
 (dst/'artifacts.json').write_text(json.dumps(a))
