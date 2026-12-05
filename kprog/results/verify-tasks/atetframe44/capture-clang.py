#!/usr/bin/env python3
import gzip,shutil,subprocess,sys
from pathlib import Path
args=sys.argv[1:]
rc=subprocess.run(['/var/tmp/kprog-worktrees/kprog-atetframe44/kprog/stock-path/bin/clang',*args],stdin=subprocess.DEVNULL).returncode
if rc==0 and '-stop-before=prologepilog' in args and '-o' in args:
 output=Path(args[args.index('-o')+1])
 key=next((p.name for p in output.parents if 'post-' in p.name),output.parent.name)
 with output.open('rb') as src,gzip.open('/workspaces/kprog-raw/atetframe44/mir/'+key+'.mir.gz','wb') as dst:shutil.copyfileobj(src,dst)
sys.exit(rc)
