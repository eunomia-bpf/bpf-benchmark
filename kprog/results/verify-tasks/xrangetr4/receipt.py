from pathlib import Path
import json,csv,subprocess,hashlib,gzip,shutil
R=Path('/workspaces/kprog-raw/xrangetr4');O=R/'receipt';O.mkdir(exist_ok=True);T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
base={d['post']:d for d in json.loads((R/'baseline.json').read_text())};rows=[];hashes={}
for p in sorted((R/'final-checked-decisions').glob('*.json')):
 a=json.loads(p.read_text());post=a['post'];b=base[post]
 assert a['status'] in ('accepted','refused')
 old=Path(b['B']);new=Path(a['object']);peq=old.with_name('trusted_x86.proof.o').read_bytes()==new.with_name('trusted_x86.proof.o').read_bytes();assert peq
 vals=None
 for phase,d in [('before',b),('after',a)]:
  log=Path(d['verifier_log']);out=subprocess.check_output(['python3',str(T/'vlog.py'),str(log)],stdin=subprocess.DEVNULL,text=True)
  (O/(post+'.'+phase+'.vlog.tsv')).write_text(out);shutil.copyfile(log,O/(post+'.'+phase+'.log.gz'))
  if phase=='after':vals=out.strip().split('\t')
  if phase=='after' and d['status']=='refused':
   q=subprocess.run(['python3','/workspaces/kprog-raw/xrange8/xrange9/anchored/btf-near.py',str(new),vals[2][1:]],capture_output=True,text=True,stdin=subprocess.DEVNULL)
   (O/(post+'.after.B.txt')).write_text(q.stdout+q.stderr)
   lines=gzip.open(log,'rt').read().splitlines();end=next((i for i,l in enumerate(lines) if l.startswith('verification time')),len(lines));(O/(post+'.after.state.txt')).write_text('\n'.join(lines[max(0,end-20):end+2])+'\n')
  hashes[str(log)]=hashlib.sha256(log.read_bytes()).hexdigest()
 for obj in (old,new,new.with_name('trusted_x86.proof.o')):hashes[str(obj)]=hashlib.sha256(obj.read_bytes()).hexdigest()
 shutil.copyfile(new.with_name('gen.json'),O/(post+'.generation.json'));shutil.copyfile(a['context'],O/(post+'.context.json'))
 rows.append(dict(post=post,app='tracee',before=b['status'],after=a['status'],P_comparison='same',source_commit=a['source_commit'],comparison=a['comparison'],mode=a['mode'],B_index=vals[2],refusal=vals[3],processed=vals[4],stack=vals[5],B=a['object'],context=a['context'],verifier_log=a['verifier_log']))
with (O/'programs.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
for name in ('check.py','check_cases.py','check-cases.log','requests.tsv','generate-final.sh','final-generation.log','final-check.log','final-guest.log','final-vindex.jsonl','final-verification-identity.json','census-comparisons.tsv','receipt.py'):
 p=R/name
 if p.is_file():shutil.copyfile(p,O/p.name)
for p in (R/'final-checked-decisions').glob('*.json'):
 d=O/'final-checked-decisions';d.mkdir(exist_ok=True);shutil.copyfile(p,d/p.name)
(O/'raw-artifacts.sha256').write_text(''.join(v+'  '+k+'\n' for k,v in sorted(hashes.items())))
counts=dict(before=sum(r['before']=='accepted' for r in rows),after=sum(r['after']=='accepted' for r in rows),total=len(rows),losses=sum(r['before']=='accepted' and r['after']!='accepted' for r in rows),first_loads=sum(r['mode']=='first-load' for r in rows))
(O/'counts.json').write_text(json.dumps(counts,indent=2));print(json.dumps(counts))
