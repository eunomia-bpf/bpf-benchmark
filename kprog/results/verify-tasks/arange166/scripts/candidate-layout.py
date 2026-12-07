exec(open('/workspaces/kprog-raw/arange166/probe.py').read().split('row=')[0])
import subprocess
T=next(Path('/var/tmp/kprog-tmp/arange166/generate').glob('post-fSeJSO/*/cache/.build-*/generated/frontend-regions'));source=T/'partition-main.c'
cmd=[str(W/'kprog/stock-path/bin/clang'),*s.b_flags(),'-Xclang','-fdump-record-layouts-complete','-fsyntax-only',str(source)]
r=subprocess.run([str(x) for x in cmd],stdin=subprocess.DEVNULL,capture_output=True,text=True)
Path('/workspaces/kprog-raw/arange166/candidate-record-layouts.log').write_text(r.stdout+r.stderr)
print('layout',r.returncode)
