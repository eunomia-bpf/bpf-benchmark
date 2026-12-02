"""After generation, reuse one B for byte-identical generation inputs."""
import collections,hashlib,json,os,time
from pathlib import Path
D=Path('/workspaces/kprog-raw/verify-fix-min-20261202')
rows=[s.split('\t') for s in (D/'requests-all-vfmin4.tsv').read_text().splitlines()]
required=[s.split('\t') for file in ('requests-94.tsv','requests-rest-unique-vfmin4.tsv') for s in (D/file).read_text().splitlines()]
while not all((D/'gen-vfmin4'/(r[0]+'-'+r[2])/'gen.json').is_file() for r in required):time.sleep(15)
groups=collections.defaultdict(list)
for r in rows:
    identity=(r[3],hashlib.sha256(Path(r[4]).read_bytes()).hexdigest(),hashlib.sha256(Path(r[5]).read_bytes()).hexdigest())
    groups[identity].append(r)
receipt=['key\tproducer\tentry\tnative_sha256\tmetadata_sha256\tB_sha256']
for identity,rs in groups.items():
    source=next(D/'gen-vfmin4'/(r[0]+'-'+r[2]) for r in rs if (D/'gen-vfmin4'/(r[0]+'-'+r[2])/'gen.json').is_file())
    for r in rs:
        key=r[0]+'-'+r[2];dst=D/'gen-vfmin4'/key
        if (dst/'gen.json').is_file():continue
        dst.mkdir(exist_ok=True)
        for p in source.iterdir():
            if p.name in ('gen.json','artifacts.json'):continue
            os.link(p,dst/p.name)
        g=json.loads((source/'gen.json').read_text());g.update(run=r[0],app=r[1],post=r[2],entry=r[3],reused_from=str(source))
        if g['status']=='generated':
            art=json.loads((source/'artifacts.json').read_text())
            art.update(native_object=r[4],native_proof_object=str(dst/'trusted_x86.proof.o'),simulator_object=str(dst/'trusted_x86.bpf.o'))
            (dst/'artifacts.json').write_text(json.dumps(art))
        (dst/'gen.json').write_text(json.dumps(g))
        receipt.append('\t'.join([key,str(source),*identity,hashlib.sha256((dst/'trusted_x86.bpf.o').read_bytes()).hexdigest() if g['status']=='generated' else '']))
(D/'reuse-vfmin4.tsv').write_text('\n'.join(receipt)+'\n')
print('shared',len(receipt)-1,flush=True)
