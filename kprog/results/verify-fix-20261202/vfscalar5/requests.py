"""Generate once for byte-identical inputs, then load every request separately."""
import hashlib,json,os,shutil,sys
from pathlib import Path
R=Path('/workspaces/kprog-raw/verify-fix-scalar5-20261202')
source=Path('/workspaces/kprog-raw/verify-fix-scalar4-20261202/requests.tsv')
rows=source.read_text().splitlines()
if len(sys.argv)>2:rows=[l for l in rows if l.split('	')[1]==sys.argv[2]]
identity={}; aliases={}; unique=[]
for line in rows:
    f=line.split('\t'); key=f[0]+'-'+f[2]
    signature=(f[3], hashlib.sha256(Path(f[4]).read_bytes()).hexdigest(),hashlib.sha256(Path(f[5]).read_bytes()).hexdigest())
    if signature not in identity: identity[signature]=key; unique.append(line)
    aliases[key]=identity[signature]
if sys.argv[1]=='prepare':
    (R/'requests.tsv').write_text('\n'.join(rows)+'\n')
    (R/'unique.tsv').write_text('\n'.join(unique)+'\n')
    for i in range(2): (R/f'part{i}.tsv').write_text('\n'.join(rows[i::2])+'\n')
    (R/'identical-inputs.tsv').write_text('request\tproducer\n'+''.join(k+'\t'+v+'\n' for k,v in aliases.items()))
    print('requests',len(rows),'unique inputs',len(unique),flush=True)
else:
    for line in rows:
        f=line.split('\t');key=f[0]+'-'+f[2];producer=aliases[key]
        if key==producer:continue
        dst=R/'gen'/key;src=R/'gen'/producer
        if dst.exists():continue
        dst.mkdir()
        for name in ('trusted_x86.bpf.o','generation.log','cache.json'):
            if (src/name).is_file():os.link(src/name,dst/name)
        data=json.loads((src/'gen.json').read_text());data.update(run=f[0],app=f[1],post=f[2],entry=f[3])
        (dst/'gen.json').write_text(json.dumps(data))
        if (src/'artifacts.json').is_file():
            art=json.loads((src/'artifacts.json').read_text());art['simulator_object']=str(dst/'trusted_x86.bpf.o')
            (dst/'artifacts.json').write_text(json.dumps(art))
    print('expanded',len(rows),'per-request objects',flush=True)
