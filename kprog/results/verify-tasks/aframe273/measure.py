import json,os,subprocess,sys,time
from pathlib import Path
started=time.monotonic()
p=subprocess.Popen(sys.argv[1:],stdin=subprocess.DEVNULL)
_,status,usage=os.wait4(p.pid,0)
p.returncode=os.waitstatus_to_exitcode(status)
Path('/workspaces/kprog-raw/aframe273/generation-resource.json').write_text(json.dumps(dict(command=sys.argv[1:],returncode=p.returncode,max_rss_kib=usage.ru_maxrss,seconds=round(time.monotonic()-started,3)),indent=2)+'\n')
sys.exit(p.returncode)
