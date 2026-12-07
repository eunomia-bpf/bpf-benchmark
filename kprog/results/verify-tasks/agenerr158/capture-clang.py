#!/usr/bin/env python3
import os,sys,shutil
from pathlib import Path
args=sys.argv[1:]
if ('-c' in args or '-S' in args) and any(x.endswith('.bpf.c') for x in args):
 shutil.copyfile(next(x for x in args if x.endswith('.bpf.c')), '/var/tmp/kprog-tmp/agenerr158/candidate.c')
real='/usr/lib/llvm-18/bin/clang'
os.execv(real,[real,'-include','/var/tmp/kprog-worktrees/kprog-agenerr158/kprog/stock-path/include/stock_native_input.h',*args])
