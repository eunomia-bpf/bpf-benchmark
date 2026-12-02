"""Complete the committed candidate's missing B without replacing retained products."""
import concurrent.futures as cf
import importlib.util,json,subprocess,sys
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
with cf.ThreadPoolExecutor(int(workers)) as pool:
    for i,(key,status) in enumerate(pool.map(lambda r:g.one(r,out,scratch),rows),1):
        print(i,len(rows),key,status,flush=True)
