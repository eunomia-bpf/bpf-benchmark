"""Run the per-request generator and retain the locked source identity."""
import importlib.util,sys,subprocess,hashlib,json,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
spec=importlib.util.spec_from_file_location('verify_gen','/workspaces/repository/kprog/verify/gen.py')
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
original=g.one_unlocked
binary=Path('/workspaces/repository/runner/build-llvmbpf/native_loader/packet-bounds')
def recorded(row,out,scratch):
 dst=Path(out)/(row[0]+'-'+row[2]);dst.mkdir(parents=True,exist_ok=True)
 if not (dst/'provenance.json').exists():
  patch=os.environ.get('GEN_SOURCE_PATCH','')
  rec=dict(source_parent=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
      verification_tool=subprocess.check_output(['git','log','-1','--format=%H','--','kprog/verify'],text=True).strip(),
      packet_bounds_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),source_patch=patch,
      native_sha256=hashlib.sha256(Path(row[4]).read_bytes()).hexdigest())
  (dst/'provenance.json').write_text(json.dumps(rec,indent=2)+'\n')
 return original(row,out,scratch)
g.one_unlocked=recorded
req,out,scratch,workers=sys.argv[1:5]
rows=[l.split('\t') for l in Path(req).read_text().splitlines() if l.split('\t')[3]]
with ThreadPoolExecutor(int(workers)) as pool:
 for i,(key,status) in enumerate(pool.map(lambda r:g.one(r,out,scratch),rows),1):print(i,len(rows),key,status,flush=True)
