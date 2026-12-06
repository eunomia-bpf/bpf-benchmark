from pathlib import Path
import os,sys,subprocess
root=Path('/var/tmp/kprog-worktrees/kprog-aframe202');raw=Path('/workspaces/kprog-raw/aframe202');scratch=Path('/var/tmp/kprog-tmp/aframe202')
sys.path.insert(0,str(root/'kprog/arm64'));os.environ['KPROG_ARM64_SYSROOT']=str(root/'.cache/qemu-arm64-root')
from trusted_specializer import b_flags
cmd=['/usr/lib/llvm-18/bin/clang','-include',str(root/'kprog/stock-path/include/stock_native_input.h'),*map(str,b_flags()),'-ftime-report','-Xclang','-print-stats','-Xclang','-disable-llvm-passes','-emit-llvm','-c',str(scratch/'source/trusted_arm64.bpf.c'),'-o',str(scratch/'profile.bc')]
with (raw/'profile.log').open('w') as f:
 p=subprocess.run(['/usr/bin/time','-v','-o',str(raw/'profile.time'),'env','LD_PRELOAD='+str(scratch/'heap.so'),*cmd],stdout=f,stderr=f,stdin=subprocess.DEVNULL)
(raw/'profile.rc').write_text(str(p.returncode)+'\n')
