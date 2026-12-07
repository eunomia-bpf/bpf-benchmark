import subprocess,time,signal,json,resource
from pathlib import Path
r=Path('/workspaces/kprog-raw/arange171'); command=['/usr/lib/llvm-18/bin/clang', '-include', '/var/tmp/kprog-worktrees/kprog-arange170/kprog/stock-path/include/stock_native_input.h', '-w', '-g', '-O2', '-mcpu=v4', '-target', 'bpf', '-mllvm', '-bpf-stack-size=4096', '-D__TARGET_ARCH_arm64', '-Xclang', '-fdebug-pass-manager', '-c', '/var/tmp/kprog-tmp/arange170/generate/post-fSeJSO/arm64_qemu_corpus_19700101_000003_665543-post-fSeJSO/cache/.build-b4358df3efba6507792c740d3374543019035790c32d607055eb686547e3e6f8-fy_e6btm/generated/trusted_arm64.bpf.bounds.bc', '-mllvm', '-stop-before=prologepilog', '-o', '/var/tmp/kprog-tmp/arange171/diagnostic.mir']
start=time.monotonic()
with (r/'backend-original.log').open('w') as log:
 p=subprocess.Popen(command,stdin=subprocess.DEVNULL,stderr=subprocess.PIPE,stdout=subprocess.DEVNULL,text=True,start_new_session=True)
 (r/'backend-original-child.pid').write_text(str(p.pid))
 for line in p.stderr:
  log.write('%.6f '%(time.monotonic()-start)+line);log.flush()
 rc=p.wait()
(r/'backend-original.json').write_text(json.dumps(dict(command=command,seconds=time.monotonic()-start,returncode=rc)))
