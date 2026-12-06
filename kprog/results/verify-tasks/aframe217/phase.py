#!/usr/bin/python3
from pathlib import Path
import sys, os, subprocess, resource, time, json
raw = Path('/workspaces/kprog-raw/aframe217')
tmp = Path('/var/tmp/kprog-tmp/aframe217')
args = sys.argv[1:]
role = Path(sys.argv[0]).name
if role == 'opt-18':
    source = next(x for x in args if x.endswith('.unoptimized.bc'))
    keep = tmp/'candidate.bc'
    if not keep.exists(): os.link(source, keep)
    split = tmp/'split-candidate.bc'
    command = [sys.executable, str(raw/'phase.py'), 'extract', str(tmp/'optimizer-region'), source, str(split), 'arm64_l_2b6c', 'arm64_l_2da8']
    result = subprocess.run(command, stdin=subprocess.DEVNULL)
    if result.returncode: sys.exit(result.returncode)
    args = [str(split) if x == source else x for x in args]
    phase = 'optimization'
    command = ['/usr/bin/opt-18', *args]
elif role == 'clang-phase':
    phase = 'preprocessing' if '-E' in args else 'frontend' if '-emit-llvm' in args else 'backend'
    command = ['/var/tmp/kprog-worktrees/kprog-aframe217/kprog/stock-path/bin/clang', *args]
else:
    phase, *command = args
(raw/(phase+'.args.json')).write_text(json.dumps(command)+'\n')
start = time.monotonic()
result = subprocess.run(command, stdin=subprocess.DEVNULL)
(raw/(phase+'.json')).write_text(json.dumps(dict(returncode=result.returncode, seconds=time.monotonic()-start, peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss))+'\n')
sys.exit(result.returncode if result.returncode >= 0 else 128-result.returncode)
