from pathlib import Path
import csv,json,subprocess,hashlib
D=Path('kprog/results/verify-tasks/census25')
def call(*a):return subprocess.check_output(list(a),stdin=subprocess.DEVNULL,text=True).strip()
def ancestor(c):return subprocess.run(['git','merge-base','--is-ancestor',c,'master'],stdin=subprocess.DEVNULL,capture_output=True).returncode==0
def patch(c):
 paths=call('git','diff-tree','--no-commit-id','--name-only','-r',c).splitlines();paths=[p for p in paths if not p.startswith('kprog/docs/') and not p.startswith('kprog/results/')]
 diff=subprocess.check_output(['git','show','--format=',c,'--',*paths],stdin=subprocess.DEVNULL)
 p=subprocess.run(['git','patch-id','--stable'],input=diff,capture_output=True,check=True);return p.stdout.decode().split()[0] if p.stdout else ''
out={}
for arch in ['x86','arm64']:
 for r in csv.DictReader((D/(arch+'.tsv')).open(),delimiter='\t'):
  if r['status']!='accepted' or r['baseline_status']=='accepted':continue
  c=r['source_commit'];source=call('git','rev-parse',c);land=source if ancestor(source) else '';kind='source ancestor of master'
  if not land:
   title=call('git','show','-s','--format=%s',source);cs=call('git','log','master','--format=%H','--fixed-strings','--grep='+title).splitlines();pid=patch(source)
   for x in cs:
    if call('git','show','-s','--format=%s',x)==title and patch(x)==pid:land=x;kind='matching production patch identity on master';break
  out[arch+':'+r['request']]=dict(source=source,landed=land,association=kind if land else 'receipt association needed',production_patch_id=patch(source),receipt=r['receipt'])
(D/'landed-associations.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(imported=len(out),mapped=sum(bool(x['landed']) for x in out.values()),missing={k:v for k,v in out.items() if not v['landed']})))
snapshot=json.loads((D/'snapshot.json').read_text());pinned=snapshot['master']
assert all(subprocess.run(['git','merge-base','--is-ancestor',x['landed'],pinned],capture_output=True).returncode==0 for x in out.values())
for arch in ['x86','arm64']:
 p=D/(arch+'.tsv');rs=list(csv.DictReader(p.open(),delimiter='\t'))
 for r in rs:
  x=out.get(arch+':'+r['request']);r['landed_source_commit']=x['landed'] if x else '';r['landing_association']=x['association'] if x else 'retained prior census; no new source association required'
  if r['request']=='post-vEQ3SG':r['receipt']='kprog/results/verify-tasks/xrange14'
  if arch=='arm64' and r['request'] in ['post-RWetOk','post-tOqwks']:r['receipt']='kprog/results/verify-tasks/copyhelper/round19'
 with p.open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(rs[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rs)
