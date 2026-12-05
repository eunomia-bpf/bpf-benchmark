from pathlib import Path
import sys,subprocess,json,hashlib,shutil,concurrent.futures as cf,time
ROOT=Path('/var/tmp/kprog-worktrees/kprog-xframe54');sys.path.insert(0,str(ROOT/'kprog'));sys.path.insert(0,str(ROOT/'kprog/x86'))
from trusted_specializer import compile_simulator_from_frontend
R=Path('/workspaces/kprog-raw/xframe54');S=Path('/var/tmp/kprog-tmp/xframe54')
commit=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()
compiler=ROOT/'runner/build-llvmbpf/native_loader/packet-bounds'
rows=[x.split('\t') for x in Path('/workspaces/kprog-raw/xframe31/pilots.tsv').read_text().splitlines()]
def one(row):
 runid,app,post,entry=row[:4];dest=R/'candidate-gen'/f'{runid}-{post}';dest.mkdir(parents=True,exist_ok=True);work=S/(post+'-candidate');work.mkdir(exist_ok=True)
 source=work/'trusted_x86.bpf.c';frontend=S/(post+'-bounds-input.bc');before=Path('/workspaces/kprog-raw/xframe52/gen')/dest.name
 t=time.monotonic()
 def command(args):
  p=subprocess.run(list(map(str,args)),cwd=ROOT,stdin=subprocess.DEVNULL,capture_output=True,text=True)
  with (dest/'commands.jsonl').open('a') as f:f.write(json.dumps(dict(command=list(map(str,args)),exit=p.returncode))+'\n')
  with (dest/'generation.log').open('a') as f:f.write(p.stdout+p.stderr)
  p.check_returncode()
 try:
  obj=dest/'trusted_x86.bpf.o'
  compile_simulator_from_frontend(str(ROOT/'kprog/stock-path/bin/clang'),source,obj,command,frontend=frontend,bounds_compiler=compiler)
  shutil.copyfile(before/'trusted_x86.proof.o',dest/'trusted_x86.proof.o')
  art=json.loads((before/'artifacts.json').read_text());art['simulator_object']=str(obj);art['native_proof_object']=str(dest/'trusted_x86.proof.o');(dest/'artifacts.json').write_text(json.dumps(art))
  record=dict(status='generated',run=runid,app=app,post=post,entry=entry,source_commit=commit,verify_commit='c65d03ba6587a59916d4e33853e8757c12664b10',frontend=str(frontend),frontend_sha256=hashlib.sha256(frontend.read_bytes()).hexdigest(),compiler_sha256=hashlib.sha256(compiler.read_bytes()).hexdigest(),seconds=round(time.monotonic()-t,1))
 except Exception as e:record=dict(status='error',post=post,source_commit=commit,error=str(e),seconds=round(time.monotonic()-t,1))
 (dest/'gen.json').write_text(json.dumps(record,indent=2));print(post,record['status'],record['seconds'],flush=True)
with cf.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(one,rows))
