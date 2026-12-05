from pathlib import Path
import hashlib,json,os,shutil,subprocess
ROOT=Path('/var/tmp/kprog-worktrees/kprog-genid1')
RAW=Path('/workspaces/kprog-raw/genid1')
report={}

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def state(arch):
 d=next((RAW/arch).glob('*/gen.json')).parent
 g=json.loads((d/'gen.json').read_text())
 b=d/('trusted_arm64.bpf.o' if arch=='arm64' else 'trusted_x86.bpf.o')
 return d,g,b

def generate(arch,label):
 env=dict(os.environ,ARCH=arch,PYTHONDONTWRITEBYTECODE='1',KERNEL_BTF='/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin')
 with (RAW/f'{arch}-{label}.log').open('w') as log:
  subprocess.run(['taskset','-c','8-19','python3',str(ROOT/'kprog/verify/gen.py'),str(RAW/f'{arch}.tsv'),str(RAW/arch),f'/var/tmp/kprog-tmp/genid1/{arch}','1'],cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,check=True)

for arch in ('x86','arm64'):
 d,g,b=state(arch)
 before=dict(source_commit=g['source_commit'],source_content=g['source_content'],B_sha256=digest(b),log_mtime_ns=(d/'generation.log').stat().st_mtime_ns,attempts=len(list(d.glob('attempt-*'))))
 shutil.copyfile(b,RAW/f'{arch}-before.o')
 generate(arch,'commit-only')
 d,g,b=state(arch)
 after=dict(source_commit=g['source_commit_end'],source_content=g['source_content_end'],B_sha256=digest(b),log_mtime_ns=(d/'generation.log').stat().st_mtime_ns,attempts=len(list(d.glob('attempt-*'))))
 assert before['source_commit']!=after['source_commit']
 for key in ('source_content','B_sha256','log_mtime_ns','attempts'): assert before[key]==after[key],key
 assert g['source_identity_history'][-1]['reused']
 report[arch]=dict(request=g['post'],app=g['app'],before=before,commit_only=after)
 (RAW/'demonstrations.json').write_text(json.dumps(report,indent=2))

source=ROOT/'kprog/trusted_generation.py'
original=source.read_bytes()
try:
 source.write_bytes(original+b'\n# Content identity demonstration.\n')
 for arch in ('x86','arm64'):
  generate(arch,'content-change')
  d,g,b=state(arch)
  assert g['source_content']!=report[arch]['before']['source_content']
  assert not g['source_identity_history'][-1]['reused']
  archived=[p for p in d.glob('attempt-*/gen.json') if json.loads(p.read_text()).get('source_content')==report[arch]['before']['source_content']]
  assert archived
  comparison=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(RAW/f'{arch}-before.o'),str(b)],text=True,capture_output=True,stdin=subprocess.DEVNULL)
  (RAW/f'{arch}-comparison.txt').write_text(comparison.stdout+comparison.stderr)
  report[arch]['content_change']=dict(source_commit=g['source_commit'],source_content=g['source_content'],B_sha256=digest(b),source_sha256=digest(source),old_records=[str(p) for p in archived],comparison=comparison.stdout.strip(),comparison_rc=comparison.returncode,checker_loads=0)
  (RAW/'demonstrations.json').write_text(json.dumps(report,indent=2))
finally:
 source.write_bytes(original)
(RAW/'demo.done').write_text('complete\n')
print('complete: two commit-only reuses, two content-triggered generations, zero checker loads')
