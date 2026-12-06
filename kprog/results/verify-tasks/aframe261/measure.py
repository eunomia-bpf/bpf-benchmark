#!/usr/bin/python3
import sys,subprocess,os,time,json
out=sys.argv[1];start=time.monotonic();p=subprocess.Popen(sys.argv[2:],stdin=subprocess.DEVNULL)
_,status,u=os.wait4(p.pid,0);rc=os.waitstatus_to_exitcode(status);p.returncode=rc
open(out,'w').write(json.dumps(dict(exit=rc,seconds=time.monotonic()-start,peak_rss_kib=u.ru_maxrss,user=u.ru_utime,system=u.ru_stime)))
sys.exit(rc if rc>=0 else 128-rc)
