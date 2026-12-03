from pathlib import Path
import collections,datetime,gzip,hashlib,json,re,shutil,subprocess
R=Path('/workspaces/kprog-raw/formal75')
O=Path('/workspaces/repository/kprog/formal/results/m5-m6-current-sites-recount-20261203')
labels=['sites','lake','downstream','lake2','dependents','lake3','continuation','lake4','observers','lake5','globals','lake6','check6','flags','lake7','check7']
checks={}; failures=[]
for name in labels:
 p=R/(name+'.json')
 if p.exists():checks[name]=json.loads(p.read_text())
 log=R/(name+'.log')
 if log.exists():
  raw=log.read_bytes()
  (O/(name+'.log.gz')).write_bytes(gzip.compress(raw,mtime=0))
  errors=collections.defaultdict(list)
  for m in re.finditer(r'(?m)^error: (KProgFormal/[^:]+):(\d+):(\d+): (.*)',raw.decode(errors='replace')):
   errors[m[1]].append(dict(line=int(m[2]),message=m[4]))
  if errors:failures.append(dict(label=name,modules=[dict(file=k,count=len(v),first=v[0]) for k,v in errors.items()]))
(O/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
(O/'failures.json').write_text(json.dumps(failures,indent=2)+'\n')
for n in ['build.sh','full.sh','full2.sh','next.sh','next2.sh','next3.sh','next4.sh','next5.sh','monitor.py','recount.py','collect.py','finish.py','proof-before.json','replacements.json','start-head.txt']:
 shutil.copyfile(R/n,O/n)
shutil.copyfile('/workspaces/kprog-raw/formal74/focused.json',O/'predecessor-focused.json')
for n in ['proof','downstream','dependents','continuation','observers','globals','finalmeta','flags']:
 for suffix in ['-message.txt','-commit.log']:
  if (R/(n+suffix)).exists():shutil.copyfile(R/(n+suffix),O/(n+suffix))
rows=[tuple(map(int,x.split())) for x in subprocess.check_output(['ps','-eo','pid=,ppid='],text=True).splitlines()]
owners=set()
for p in R.glob('*.pid'):
 try:
  pid=int(p.read_text());cmd=Path(f'/proc/{pid}/cmdline').read_bytes().replace(b'\0',b' ').decode()
  if 'formal75' in cmd or 'lake build' in cmd:owners.add(pid)
 except (ValueError,FileNotFoundError,ProcessLookupError):pass
while True:
 new=owners|{pid for pid,ppid in rows if ppid in owners}
 if new==owners:break
 owners=new
processes=[]
for pid in sorted(owners):
 try:processes.append(dict(pid=pid,command=Path(f'/proc/{pid}/cmdline').read_bytes().replace(b'\0',b' ').decode()))
 except (FileNotFoundError,ProcessLookupError):pass
(O/'active-processes.json').write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),processes=processes),indent=2)+'\n')
print(json.dumps(dict(checks={k:v['exit'] for k,v in checks.items()},active=len(processes)),indent=2))
