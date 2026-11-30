"""Build the existing loader components; retain products without replacing a root."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, os, subprocess, traceback
ROOT=Path('/workspaces/repository')
RAW=Path('/workspaces/kprog-raw/perf/post-verdict-20261130/one-generation-path-20261130')
ANALYSIS=Path('/var/tmp/kprog-tmp/perf/one-generation-path-20261130');ANALYSIS.mkdir(parents=True,exist_ok=True)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save():
 (RAW/'build-controller.json').write_text(json.dumps(record,indent=2)+'\n')
record=dict(pid=os.getpid(),started=datetime.now(timezone.utc).isoformat(),status=None,command=['make','-f','kprog/results/post-verdict-20261130/Makefile','build'],scope='Offline x86/ARM loader and B compiler component build through existing recipe/locks. No guest, B load, native execution, image/root/export replacement, P compile or timing.')
inputs=list(json.loads((RAW/'source-before.json').read_text()))+['kprog/x86/packet_bounds_ir.cpp','kprog/arm64/arm64_sim_direct.h','kprog/arm64/arm64_sim_local_bpf.h','kprog/arm64/micro-prog/generate_micro_sim_proofs.py']
record['source_sha256']={p:sha(ROOT/p) for p in inputs}
arm_root=ROOT/'.cache/qemu-arm64-root/usr/local/lib/bpfrejit/libnative_loader.so'
record['accepted_arm_root_loader_before']=sha(arm_root);save()
try:
 with (ANALYSIS/'build.log').open('w') as log:record['status']=subprocess.run(record['command'],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT).returncode
 record['accepted_arm_root_loader_after']=sha(arm_root)
 assert record['accepted_arm_root_loader_after']==record['accepted_arm_root_loader_before']
 record['products']={}
 if record['status']==0:
  for arch,build,machine in [('x86','build-llvmbpf',62),('arm64','build-arm64-llvmbpf',183)]:
   tool=ROOT/'runner'/build/'native_loader/packet-bounds';loader=tool.parent/'libnative_loader.so'
   with tool.open('rb') as f:header=f.read(20)
   assert header[:4]==b'\x7fELF' and int.from_bytes(header[18:20],'little')==machine
   stage=ROOT/'vendor/build/native-bpf'/arch/'stage/kprog-service';names=json.loads((stage/'files.json').read_text())
   assert 'packet-bounds' in names and sha(stage/'packet-bounds')==sha(tool)
   record['products'][arch]=dict(tool=dict(path=str(tool),bytes=tool.stat().st_size,sha256=sha(tool),elf_machine=machine),loader=dict(path=str(loader),bytes=loader.stat().st_size,sha256=sha(loader)),service_files={n:sha(stage/n) for n in names})
except Exception:
 record.update(status=1,error=traceback.format_exc())
record['log']=dict(path=str(ANALYSIS/'build.log'),bytes=(ANALYSIS/'build.log').stat().st_size,sha256=sha(ANALYSIS/'build.log'))
record['source_sha256_after']={p:sha(ROOT/p) for p in record['source_sha256']}
record['finished']=datetime.now(timezone.utc).isoformat();save();(RAW/'build-exit-code').write_text(str(record['status'])+'\n')
raise SystemExit(record['status'])
