from pathlib import Path
import os,subprocess,sys
r=Path('/workspaces/kprog-raw/aframe168');os.environ.update(ARCH='arm64',KERNEL_BTF='/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin');jobs=[subprocess.Popen([sys.executable,str(r/'gen-one.py'),str(i)],stdin=subprocess.DEVNULL) for i in (0,1)];codes=[p.wait() for p in jobs];codes += [int((r/('generation-%d.rc'%i)).read_text()) for i in (0,1)];(r/'generate.rc').write_text(str(max(codes))+'\n')
