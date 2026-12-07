#!/usr/bin/python3
import gzip,json,os,resource,shutil,subprocess,sys,time
from pathlib import Path
root=Path('/workspaces/kprog-raw/arange173');records=root/'compiler';records.mkdir(exist_ok=True)
started=time.monotonic();child=subprocess.Popen(['/var/tmp/kprog-worktrees/kprog-arange173/kprog/stock-path/bin/clang',*sys.argv[1:]],stdin=subprocess.DEVNULL)
_,status,usage=os.wait4(child.pid,0);rc=os.waitstatus_to_exitcode(status)
record=dict(command=sys.argv[1:],returncode=rc,seconds=time.monotonic()-started,max_rss_kib=usage.ru_maxrss)
if rc == 0 and '-stop-before=prologepilog' in sys.argv:
 source=Path(sys.argv[sys.argv.index('-o')+1]);destination=root/(os.environ['KPROG_REQUEST']+'-before.mir.gz')
 with source.open('rb') as src,gzip.open(destination,'wb',compresslevel=1) as dst:shutil.copyfileobj(src,dst)
 record['retained_mir']=str(destination)
(records/(str(os.getpid())+'.json')).write_text(json.dumps(record)+'\n');sys.exit(rc)
