from pathlib import Path
import sys,os,json,subprocess
root=Path('/var/tmp/kprog-worktrees/kprog-aframe196');scratch=Path('/var/tmp/kprog-tmp/aframe196/compact');qroot=root/'.cache/qemu-arm64-root'
os.environ.update(KPROG_ARM64_SYSROOT=str(qroot),QEMU_LD_PREFIX=str(qroot),QEMU_SET_ENV='LD_LIBRARY_PATH=/usr/lib/llvm-18/lib:/usr/lib/aarch64-linux-gnu',KPROG_KERNEL_BTF='/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin',KPROG_REAL_CLANG='/usr/lib/llvm-18/bin/clang')
sys.path.insert(0,str(root/'kprog/arm64'));import trusted_specializer as ts
from trusted_service import normalize
row=Path('/workspaces/kprog-raw/aframe181/first.tsv').read_text().strip().split('\t');run=subprocess.run
class SourceReady(Exception):pass
def intercept(command,*a,**kw):
 if '-disable-llvm-passes' in command:raise SourceReady()
 return run(command,*a,**kw)
subprocess.run=intercept
try:ts.specialize(Path(row[4]).read_bytes(),row[3],normalize(json.loads(Path(row[5]).read_text())),scratch/'source',qroot/'usr/local/bin/native-link')
except SourceReady:print('source ready')
