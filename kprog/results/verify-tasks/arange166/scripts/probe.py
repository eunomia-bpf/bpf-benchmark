import sys,os,json,importlib.util
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-arange166');sys.path.insert(0,str(W/'kprog'))
spec=importlib.util.spec_from_file_location('specializer',W/'kprog/arm64/trusted_specializer.py');s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
from trusted_service import normalize
import frontend_regions as fr
class Stop(Exception):pass
def stop(*a,**kw):raise Stop()
fr.compile_partitioned=stop
Q=W/'.cache/qemu-arm64-root';os.environ.update(KPROG_ARM64_SYSROOT=str(Q),QEMU_LD_PREFIX=str(Q),QEMU_SET_ENV='LD_LIBRARY_PATH=/usr/lib/llvm-18/lib:/usr/lib/aarch64-linux-gnu',KPROG_REAL_CLANG='/usr/lib/llvm-18/bin/clang')
row=Path('/workspaces/kprog-raw/arange164/typed/requests.tsv').read_text().splitlines()[int(sys.argv[1])].split('\t')
out=Path('/var/tmp/kprog-tmp/arange166/source')/row[2]
try:s.specialize(Path(row[4]).read_bytes(),row[3],normalize(json.loads(Path(row[5]).read_text())),out,Q/'usr/local/bin/native-link')
except Stop:print('source',out/'trusted_arm64.bpf.c',flush=True)
