from pathlib import Path
import csv,json,os,sys,subprocess
r=Path(os.environ['R']);phase=sys.argv[1]
baseline='kprog/results/verify-fix-20261202/vfsmall13/programs.tsv'
latest='kprog/results/verify-fix-20261202/vfsmall17/rotate/programs.tsv'
if subprocess.run(['git','cat-file','-e','HEAD:'+latest],capture_output=True).returncode==0:baseline=latest
base={x['run']+'-'+x['post']:x for x in csv.DictReader(open(baseline),delimiter=chr(9)) if x['entry']}
context='kprog/results/verify-fix-20261202/vfscalar20/all-verdicts.json'
if subprocess.run(['git','cat-file','-e','HEAD:'+context],capture_output=True).returncode==0:
 baseline=context
 base={x['key']:dict(after_status=x['status']) for x in json.loads(subprocess.check_output(['git','show','HEAD:'+context],text=True))}
(r/'baseline-path.txt').write_text(baseline+chr(10))
rows=[x.split(chr(9)) for x in (r/(phase+'.tsv')).read_text().splitlines() if x.split(chr(9))[3]]
out=[]
for x in rows:
 key=x[0]+'-'+x[2];g=json.loads((r/'gen'/key/'gen.json').read_text());p=r/'verdicts'/(key+'.json')
 v=json.loads(p.read_text()) if p.exists() else dict(key=key,app=x[1],entry=x[3],status='generation-error',error=g['error'])
 out.append(dict(**v,before_status=base[key]['after_status']))
(r/(phase+'-verdicts.json')).write_text(json.dumps(out,indent=2)+chr(10))
for x in out:
 if phase=='affected' or x['status']!=x['before_status']:print(x['entry'],x['before_status'],x['status'],flush=True)
assert not [x for x in out if x['before_status']=='accepted' and x['status']!='accepted'],'Earlier acceptance changed'
if phase=='affected':assert all(x['status']=='accepted' for x in out),'Affected programs retain a refusal'
if phase=='remaining':
 out=sum([json.loads((r/(p+'-verdicts.json')).read_text()) for p in ('affected','application','remaining')],[])
 with (r/'counts.tsv').open('w') as f:
  w=csv.writer(f,delimiter=chr(9),lineterminator=chr(10));w.writerow(['app','before_accepted','after_accepted','programs'])
  for app in ('otel','tracee','tetragon','bcc','cilium','katran'):
   vs=[x for x in out if x['app']==app];w.writerow([app,sum(x['before_status']=='accepted' for x in vs),sum(x['status']=='accepted' for x in vs),len(vs)])
 (r/'all-verdicts.json').write_text(json.dumps(out,indent=2)+chr(10))
 assert len(out)==388
