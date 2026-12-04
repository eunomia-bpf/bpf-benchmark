from pathlib import Path
import json,csv,subprocess
R=Path('/workspaces/kprog-raw/xcensus22');M=Path('/workspaces/repository');W=Path('/var/tmp/kprog-worktrees/kprog-xcensus22');source=(R/'source-commit.txt').read_text().strip();rows=[l.split('\t') for l in (R/'requests.tsv').read_text().splitlines()];added=json.loads((R/'retained-new.json').read_text());todo=[]
landing={'5b5e1ac7e0678b4de6655cfbf2f6a05e83358e2a':('d3303002238d3efb8dd036de75bb94ad12a8f068','kprog/results/verify-tasks/copyhelper/round15/result.md'),'95dcd158c593b8df80cd5cac77c31b6d6ab73571':('29f87edfb9c5c89677d4d8bd0e48cee0d67ecda9','kprog/results/verify-tasks/copyhelper/round16/result.md')}
live=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'))
for row in rows:
 key=row[0]+'-'+row[2];hits=[r for r in live if r['request']==key and r['verdict']=='accepted'];found=False
 for h in reversed(hits):
  gp=Path(h['object']).parent/'gen.json';g=json.loads(gp.read_text());s=g['source_commit']
  if s not in landing:continue
  land,ev=landing[s];subprocess.run(['git','merge-base','--is-ancestor',land,source],cwd=W,check=True)
  added.append(dict(post=row[2],app=row[1],B=h['object'],context=json.loads(h['context']),log=h['log'],source_commit=s,landed_source_commit=land,receipt=str(M/ev),comparison='retained acceptance; zero generation and loads',retained_B=h['object'],vindex_record=h))
  # The active dispatcher checks gen.json before starting each queued request.
  d=R/'gen'/key;d.mkdir(exist_ok=True);(d/'gen.json').write_text(json.dumps(dict(run=row[0],app=row[1],post=row[2],entry=row[3],status='retained-accepted-no-generation',source_commit=s,source_diff='',retained_object=h['object'],retained_log=h['log'],landed_source_commit=land)))
  found=True;break
 if not found:todo.append(row)
(R/'requests.tsv').write_text(''.join('\t'.join(r)+'\n' for r in todo));(R/'retained-new.json').write_text(json.dumps(added,indent=2));print('retained',len(added),'generation requests',len(todo))
