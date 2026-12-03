"""Generate identical requests once and identify source inside each request lock."""
from pathlib import Path
from collections import Counter
import concurrent.futures as cf
import hashlib,importlib.util,json,os,subprocess,sys
spec=importlib.util.spec_from_file_location('gen','kprog/verify/gen.py')
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
original=g.one_unlocked
paths=['kprog/x86','kprog/stock-path','kprog/trusted_service.py','kprog/trusted_generation.py']
def checked(row,out,scratch):
 key=row[0]+'-'+row[2];p=Path(out)/key/'gen.json'
 if p.exists():return original(row,out,scratch)
 source=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 delta=subprocess.check_output(['git','diff','HEAD','--',*paths])
 compiler=Path('runner/build-llvmbpf/native_loader/packet-bounds')
 compiler_hash=hashlib.sha256(compiler.read_bytes()).hexdigest()
 result=original(row,out,scratch)
 rec=json.loads(p.read_text());rec.update(generator_commit=source,generator_patch_sha256=hashlib.sha256(delta).hexdigest(),compiler_sha256=compiler_hash)
 p.write_text(json.dumps(rec)+'\n')
 return result
g.one_unlocked=checked
req,out,scratch,workers=sys.argv[1:]
rows=[x.split('\t') for x in Path(req).read_text().splitlines() if x.split('\t')[3]]
groups={}
for row in rows:
 digest=hashlib.sha256()
 for data in (row[3].encode(),Path(row[4]).read_bytes(),Path(row[5]).read_bytes()):
  digest.update(len(data).to_bytes(8,'little'));digest.update(data)
 groups.setdefault(digest.hexdigest(),[]).append(row)
out=Path(out);out.mkdir(parents=True,exist_ok=True)
def one(item):
 signature,group=item;row=group[0];key,status=g.one(row,str(out),scratch);src=out/key
 for row in group[1:]:
  destkey=row[0]+'-'+row[2];dst=out/destkey
  if (dst/'gen.json').exists():continue
  dst.mkdir(parents=True,exist_ok=True)
  for name in ('trusted_x86.bpf.o','trusted_x86.proof.o'):
   if (src/name).exists():os.link(src/name,dst/name)
  rec=json.loads((src/'gen.json').read_text());rec.update(run=row[0],app=row[1],post=row[2],entry=row[3],generated_from=key,input_signature=signature)
  (dst/'gen.json').write_text(json.dumps(rec)+'\n')
  if (src/'artifacts.json').exists():
   art=json.loads((src/'artifacts.json').read_text());art.update(simulator_object=str(dst/'trusted_x86.bpf.o'),native_proof_object=str(dst/'trusted_x86.proof.o'))
   (dst/'artifacts.json').write_text(json.dumps(art)+'\n')
 return key,status,len(group)
counts=Counter(generated=0,error=0)
with cf.ThreadPoolExecutor(int(workers)) as pool:
 for i,future in enumerate(cf.as_completed([pool.submit(one,item) for item in groups.items()]),1):
  key,status,size=future.result();counts[status]+=size;print(i,len(groups),key,status,flush=True)
print("status counts:",json.dumps(counts,sort_keys=True),flush=True)
sys.exit(1 if counts["error"] else 0)
