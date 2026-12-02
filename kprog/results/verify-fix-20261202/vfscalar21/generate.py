"""Complete the committed candidate's missing B without replacing retained products."""
import concurrent.futures as cf
import hashlib,importlib.util,json,os,subprocess,sys
from pathlib import Path
spec=importlib.util.spec_from_file_location('gen','kprog/verify/gen.py')
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
original=g.one_unlocked
paths=['kprog/x86','kprog/stock-path','kprog/trusted_service.py','kprog/trusted_generation.py']
def checked(row,out,scratch):
    key=row[0]+'-'+row[2]
    if (Path(out)/key/'gen.json').exists():return original(row,out,scratch)
    delta=subprocess.check_output(['git','diff','e38ac0620c','--',*paths])
    if delta:raise RuntimeError('Missing B requires the e38ac0620c generator; current generator differs')
    result=original(row,out,scratch)
    p=Path(out)/key/'gen.json';rec=json.loads(p.read_text())
    rec['generator_commit']=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    rec['generator_matches']='e38ac0620c'
    p.write_text(json.dumps(rec))
    return result
g.one_unlocked=checked
req,out,scratch,workers=sys.argv[1:]
rows=[x.split('\t') for x in Path(req).read_text().splitlines() if x.split('\t')[3]]
groups={}
for row in rows:
    h=hashlib.sha256()
    for data in (row[3].encode(),Path(row[4]).read_bytes(),Path(row[5]).read_bytes()):
        h.update(len(data).to_bytes(8,'little'));h.update(data)
    groups.setdefault(h.hexdigest(),[]).append(row)
manifest=Path(out).parent/'generation-inputs.json'
producers=json.loads(manifest.read_text())
for signature,group in groups.items():producers.setdefault(signature,group[0])
manifest.write_text(json.dumps(producers,indent=2)+'\n')
def one(item):
    signature,group=item
    key,status=g.one(producers[signature],out,scratch)
    src=Path(out)/key
    for row in group:
        destkey=row[0]+'-'+row[2]
        if destkey==key:continue
        dst=Path(out)/destkey;dst.mkdir(parents=True,exist_ok=True)
        if (dst/'gen.json').exists():continue
        for name in ('trusted_x86.bpf.o','trusted_x86.proof.o'):
            if (src/name).exists():os.link(src/name,dst/name)
        rec=json.loads((src/'gen.json').read_text())
        rec.update(run=row[0],app=row[1],post=row[2],entry=row[3],generated_from=key,input_signature=signature)
        (dst/'gen.json').write_text(json.dumps(rec))
        if (src/'artifacts.json').exists():
            art=json.loads((src/'artifacts.json').read_text())
            art.update(simulator_object=str(dst/'trusted_x86.bpf.o'),native_proof_object=str(dst/'trusted_x86.proof.o'))
            (dst/'artifacts.json').write_text(json.dumps(art))
    return key,status
with cf.ThreadPoolExecutor(int(workers)) as pool:
    for i,(key,status) in enumerate(pool.map(one,groups.items()),1):
        print(i,len(groups),key,status,flush=True)
