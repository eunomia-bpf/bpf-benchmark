#!/usr/bin/env python3
import os,sys,subprocess,shutil,json,resource,time
from pathlib import Path
args=sys.argv[1:];real='/usr/lib/llvm-18/bin/clang';S=Path('/var/tmp/kprog-tmp/agenerr151');R=Path('/workspaces/kprog-raw/agenerr151');phase=os.environ.get('CAPTURE_PHASE','candidate')
if ('-c' in args or '-S' in args) and any(x.endswith('.bpf.c') for x in args):
 src=next(x for x in args if x.endswith('.bpf.c'));shutil.copyfile(src,S/(phase+'.c'))
 prep=[];i=0
 while i<len(args):
  if args[i] in ('-c','-S','-emit-llvm'):i+=1;continue
  if args[i]=='-o':i+=2;continue
  prep.append(args[i]);i+=1
 with (S/(phase+'.i')).open('w') as out:
  p=subprocess.run([real,'-include','/var/tmp/kprog-worktrees/kprog-agenerr151/kprog/stock-path/include/stock_native_input.h',*prep,'-E'],stdout=out,stdin=subprocess.DEVNULL)
 assert p.returncode==0
 if phase=='baseline':sys.exit(86)
os.execv(real,[real,'-include','/var/tmp/kprog-worktrees/kprog-agenerr151/kprog/stock-path/include/stock_native_input.h',*args])
