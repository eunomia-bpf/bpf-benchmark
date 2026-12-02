"""Reuse retained B from matching simulator sources and list missing requests."""
import hashlib,json,os,shutil,sys,collections
from pathlib import Path
R=Path('/workspaces/kprog-raw/verify-fix-scalar4-20261202')
raw=R.parent
sources=[R/'gen-smoke',raw/'verify-fix-scalar3-20261202/genA',raw/'verify-fix-scalar2-20261202/gen1']
rows=R.joinpath('requests.tsv').read_text().splitlines()
missing=[];receipt=['key\tproducer\tobject_sha256']
fill='--fill' in sys.argv
identical=collections.defaultdict(list)
if fill:
    for row in rows:
        f=row.split('\t')
        identity=(f[3],hashlib.sha256(Path(f[4]).read_bytes()).digest(),hashlib.sha256(Path(f[5]).read_bytes()).digest())
        identical[identity].append(f[0]+'-'+f[2])
    available={k:next((R/'gen-all'/x for x in v if (R/'gen-all'/x/'trusted_x86.bpf.o').is_file() and (R/'gen-all'/x/'gen.json').is_file()),None) for k,v in identical.items()}
    producers={x:available[k] for k,v in identical.items() for x in v}
    receipt=(R/'reuse.tsv').read_text().splitlines()
for row in rows:
    f=row.split('\t');key=f[0]+'-'+f[2];dst=R/'gen-all'/key
    if fill and dst.exists():continue
    src=producers[key] if fill else next((p/key for p in sources if (p/key/'trusted_x86.bpf.o').is_file()),None)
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
    g=json.loads((dst/'gen.json').read_text());g.update(run=f[0],app=f[1],post=f[2],entry=f[3])
    (dst/'gen.json').write_text(json.dumps(g))
    receipt.append(key+'\t'+str(src)+'\t'+hashlib.sha256(obj.read_bytes()).hexdigest())
(R/'reuse.tsv').write_text('\n'.join(receipt)+'\n')
if not fill:(R/'missing.tsv').write_text('\n'.join(missing)+'\n')
for i in range(0 if fill else 2):(R/f'part{i}.tsv').write_text('\n'.join(rows[i::2])+'\n')
print('retained',len(rows)-len(missing),'missing',len(missing),flush=True)
