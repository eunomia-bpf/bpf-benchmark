from pathlib import Path
import datetime,gzip,hashlib,json,re,shutil,subprocess
D=Path(__file__).resolve().parent;R=Path('/workspaces/repository');OUT=R/'kprog/formal/results/m5-m6-producer-writeback-recount-20261203'
subprocess.run(['python3',str(D/'recount.py')],check=True)
for n in ['recount.py','build.sh','monitor.py','package.py','proof-before.json','start-head.txt','replacements.json','Query.lean','next7.sh','write_report.py','continuation.txt']:
 shutil.copy2(D/n,OUT/n)
for p in D.glob('*.json'):
 v=json.loads(p.read_text())
 if isinstance(v,dict) and 'command' in v and 'exit' in v:
  shutil.copy2(p,OUT/p.name)
  log=D/(p.stem+'.log')
  if log.is_file():
   with gzip.open(OUT/(log.name+'.gz'),'wb') as f:f.write(log.read_bytes())
commits=[]
for n in ['bindings','writeback','dependents','storage','consumers']:
 p=D/(n+'-commit.log')
 if p.exists():
  m=re.search(r'commit.sh: pushed ([0-9a-f]+)',p.read_text())
  if m:
   h=m[1]
   commits.append(dict(hash=h,subject=subprocess.check_output(['git','show','-s','--format=%s',h],text=True).strip(),stat=subprocess.check_output(['git','show','--format=','--numstat',h],text=True)))
(OUT/'commits.json').write_text(json.dumps(commits,indent=2)+'\n')
rows=subprocess.check_output(['ps','-eo','pid=,ppid=,stat=,etimes=,args='],text=True).splitlines()
parsed=[]
for line in rows:
 cols=line.split(None,4)
 if len(cols)==5:parsed.append(dict(pid=int(cols[0]),ppid=int(cols[1]),stat=cols[2],elapsed_seconds=int(cols[3]),command=cols[4]))
owners={x['pid'] for x in parsed if ('bash '+str(D)+'/' in x['command'] or 'python3 '+str(D)+'/monitor.py' in x['command'])}
while True:
 new=owners|{x['pid'] for x in parsed if x['ppid'] in owners}
 if new==owners:break
 owners=new
owned=[x for x in parsed if x['pid'] in owners]
(OUT/'processes.json').write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),processes=owned),indent=2)+'\n')
(OUT/'processes.txt').write_text('\n'.join(str(x) for x in owned)+'\n')
for n in ['lake','lake2','check2','consumers']:
 p=D/(n+'.log')
 if p.exists() and not (D/(n+'.json')).exists():
  text=p.read_text()
  lines=re.findall(r'^.*\[\d+/\d+\].*$',text,re.M)[-10:]
  (OUT/(n+'-progress.txt')).write_text('\n'.join(lines)+'\n')
print('packaged',len(list(OUT.iterdir())),'files')
