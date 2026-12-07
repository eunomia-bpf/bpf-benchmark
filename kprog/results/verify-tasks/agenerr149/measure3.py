import resource,subprocess,sys,time,json
from pathlib import Path
start=time.monotonic()
p=subprocess.run(sys.argv[1:],stdin=subprocess.DEVNULL)
Path('/workspaces/kprog-raw/agenerr149/generate-time3.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,exit_code=p.returncode),indent=2)+'\n')
raise SystemExit(p.returncode)
