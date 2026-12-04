from pathlib import Path
import csv,json,hashlib,subprocess,datetime,shutil
R=Path('/workspaces/kprog-raw/xcensus22');P=Path('/workspaces/kprog-raw/xcensus21');W=Path('/var/tmp/kprog-worktrees/kprog-xcensus22');M=Path('/workspaces/repository');prev=M/'kprog/results/verify-census-x86/20261204T1121Z-refresh2'
source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=W,text=True).strip();(R/'source-commit.txt').write_text(source+'\n');(R/'session-start.txt').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat())
base=list(csv.DictReader((prev/'verdicts.tsv').open(),delimiter='\t'));pending=list(csv.DictReader((prev/'pending.tsv').open(),delimiter='\t'));scope={r['post'] for r in pending};rows=[l.split('\t') for l in (P/'all-requests.tsv').read_text().splitlines()];rows=[r for r in rows if r[2] in scope]
(R/'baseline.json').write_text(json.dumps(base));(R/'prior-pending.json').write_text(json.dumps(pending));shutil.copyfile(P/'all-requests.tsv',R/'all-requests.tsv');shutil.copyfile(P/'resolved-globals.json',R/'resolved-globals.json')
live=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'));added=[];todo=[]
for row in rows:
 key=row[0]+'-'+row[2];hits=[r for r in live if r['request']==key and r['verdict']=='accepted'];found=False
 for h in sorted(hits,key=lambda h:h['time'],reverse=True):
  gp=Path(h['object']).parent/'gen.json'
  if not gp.exists():continue
  g=json.loads(gp.read_text());s=g['source_commit']
  if g.get('source_diff') or subprocess.run(['git','merge-base','--is-ancestor',s,source],cwd=W).returncode:continue
  added.append(dict(post=row[2],app=row[1],B=h['object'],context=json.loads(h['context']),log=h['log'],source_commit=s,landed_source_commit=s,receipt=str(gp),comparison='retained acceptance; zero generation and loads',retained_B=h['object'],vindex_record=h));found=True;break
 if not found:todo.append(row)
(R/'retained-new.json').write_text(json.dumps(added,indent=2));(R/'requests.tsv').write_text(''.join('\t'.join(r)+'\n' for r in todo))
ident=json.loads((P/'verification-identity.json').read_text());ident['commit']=source
for n in ident['files']:ident['files'][n]=hashlib.sha256((W/'kprog/verify'/n).read_bytes()).hexdigest()
(R/'verification-identity.json').write_text(json.dumps(ident,indent=2))
groups={};hashes={}
for row in todo:
 ds=[]
 for f in row[4:6]:
  if f not in hashes:hashes[f]=dict(sha256=hashlib.sha256(Path(f).read_bytes()).hexdigest(),bytes=Path(f).stat().st_size)
  ds.append(hashes[f]['sha256'])
 k=json.dumps([row[1],row[3],*ds,*row[6:]])
 groups.setdefault(k,[]).append(row)
(R/'input-sha256.json').write_text(json.dumps(hashes));(R/'input-groups.json').write_text(json.dumps(list(groups.values())))
# All selected requests are generated with the pinned worktree; grouping records input identity only.
for name in ['prepare.py','load.py','inputs.py','generate.sh']:
 text=(P/name).read_text().replace('xcensus21','xcensus22')
 if name=='generate.sh':text=text.replace('/var/tmp/kprog-tmp/xcensus22 6','/var/tmp/kprog-tmp/xcensus22 3')
 if name=='load.py':text=text.replace("subprocess.run(['python3',str(R/'retain.py')],stdin=subprocess.DEVNULL,check=True)","# Retained indexed verdicts are resolved by prepare.py")
 if name=='prepare.py':text=text.replace("post='post-'+r['request'].split('-post-')[-1]","post='post-'+r['request'].split('-post-')[-1]\n if not r['request'].startswith('x86'):continue")
 (R/name).write_text(text)
(R/'inner').mkdir(exist_ok=True)
subprocess.run(['python3',str(W/'kprog/verify/inner_shapes.py'),str(R/'requests.tsv'),str(R/'inner')],stdin=subprocess.DEVNULL,check=True)
print(json.dumps(dict(source=source,cohort=len(rows),retained=len(added),generate=len(todo),input_groups=len(groups))))
