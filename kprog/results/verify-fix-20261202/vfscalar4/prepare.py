"""Reuse retained B from matching simulator sources and list missing requests."""
import hashlib,json,os,shutil
from pathlib import Path
R=Path('/workspaces/kprog-raw/verify-fix-scalar4-20261202')
raw=R.parent
sources=[R/'gen-smoke',raw/'verify-fix-scalar3-20261202/genA',raw/'verify-fix-scalar2-20261202/gen1']
rows=R.joinpath('requests.tsv').read_text().splitlines()
missing=[];receipt=['key\tproducer\tobject_sha256']
for row in rows:
    f=row.split('\t');key=f[0]+'-'+f[2];dst=R/'gen-all'/key
    src=next((p/key for p in sources if (p/key/'trusted_x86.bpf.o').is_file()),None)
    if src is None:
        missing.append(row)
        continue
    dst.mkdir(parents=True,exist_ok=True)
    obj=src/'trusted_x86.bpf.o'
    os.link(obj,dst/obj.name)
    for name in ('gen.json','generation.log','cache.json'):
        if (src/name).is_file():shutil.copyfile(src/name,dst/name)
    art=json.loads((src/'artifacts.json').read_text())
    art['simulator_object']=str(dst/obj.name)
    (dst/'artifacts.json').write_text(json.dumps(art))
    receipt.append(key+'\t'+str(src)+'\t'+hashlib.sha256(obj.read_bytes()).hexdigest())
(R/'reuse.tsv').write_text('\n'.join(receipt)+'\n')
(R/'missing.tsv').write_text('\n'.join(missing)+'\n')
for i in range(2):(R/f'part{i}.tsv').write_text('\n'.join(rows[i::2])+'\n')
print('retained',len(rows)-len(missing),'missing',len(missing),flush=True)
