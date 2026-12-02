"""Generate each identical native/metadata/entry input once per candidate."""
import concurrent.futures as cf
import hashlib, importlib.util, json, os, sys
from pathlib import Path

spec=importlib.util.spec_from_file_location('verify_gen','/workspaces/repository/kprog/verify/gen.py')
g=importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
request,output,scratch,workers=sys.argv[1:]
out=Path(output)
rows=[x.split('\t') for x in Path(request).read_text().splitlines() if x.split('\t')[3]]
groups={}
for row in rows:
    digest=hashlib.sha256()
    for data in (row[3].encode(),Path(row[4]).read_bytes(),Path(row[5]).read_bytes()):
        digest.update(len(data).to_bytes(8,'little'))
        digest.update(data)
    groups.setdefault(digest.hexdigest(),[]).append(row)
manifest=out.parent/'generation-inputs.json'
previous=json.loads(manifest.read_text()) if manifest.exists() else {}
for signature,group in groups.items():
    previous.setdefault(signature,group[0])
manifest.write_text(json.dumps(previous,indent=2)+'\n')
def one(item):
    signature,group=item
    producer=previous[signature]
    key,status=g.one(producer,output,scratch)
    src=out/key
    for row in group:
        destkey=row[0]+'-'+row[2]
        if destkey==key:continue
        dst=out/destkey
        dst.mkdir(parents=True,exist_ok=True)
        for name in ('trusted_x86.bpf.o','trusted_x86.proof.o'):
            if (src/name).exists() and not (dst/name).exists():os.link(src/name,dst/name)
        gen=json.loads((src/'gen.json').read_text())
        gen.update(run=row[0],app=row[1],post=row[2],entry=row[3],generated_from=key,input_signature=signature)
        (dst/'gen.json').write_text(json.dumps(gen))
        if (src/'artifacts.json').exists():
            artifacts=json.loads((src/'artifacts.json').read_text())
            artifacts.update(simulator_object=str(dst/'trusted_x86.bpf.o'),native_proof_object=str(dst/'trusted_x86.proof.o'))
            (dst/'artifacts.json').write_text(json.dumps(artifacts))
    return key,status,len(group)
with cf.ThreadPoolExecutor(int(workers)) as pool:
    for i,(key,status,count) in enumerate(pool.map(one,groups.items()),1):
        print(i,len(groups),key,status,'requests',count,flush=True)
