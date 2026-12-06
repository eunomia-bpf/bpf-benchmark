from pathlib import Path
import json, subprocess, datetime, csv
R=Path('/workspaces/kprog-raw/aframe167');W=Path('/var/tmp/kprog-worktrees/kprog-aframe167');OLD=Path('/workspaces/repository/kprog/results/verify-tasks/aframe161');DONE=Path('/workspaces/repository/kprog/results/verify-tasks/aframe164')
b=json.loads((OLD/'before.json').read_text());b['selected']=json.loads((DONE/'generation-incomplete.json').read_text());b['time']=datetime.datetime.now(datetime.timezone.utc).isoformat()
b['carried_acceptances']=[k for k,x in json.loads((DONE/'records-snapshot.json').read_text()).items() if x['status']=='accepted']
(R/'before.json').write_text(json.dumps(b,indent=2)+'\n');(R/'requests.tsv').write_text(''.join(b['requests'][k]+'\n' for k in b['selected']));(R/'jobs.json').write_text('[]\n')
def git(*args):return subprocess.check_output(['git','-C',str(W),*args],stdin=subprocess.DEVNULL,text=True).strip()
(R/'source-commit.txt').write_text(git('rev-parse','HEAD')+'\n');(R/'verify-commit.txt').write_text(git('log','-1','--format=%H','--','kprog/verify')+'\n')
for n in ['driver.py','load.py','server.py']:
 s=(OLD/n).read_text().replace('aframe161','aframe167').replace('AFRAME161','AFRAME167').replace('20161','20167')
 if n=='driver.py':
  s=s.replace("subprocess.run(['python3',str(R/'report.py'),'--commit'],stdin=subprocess.DEVNULL,check=True)","subprocess.run(['python3',str(R/'report.py'),'--commit'],stdin=subprocess.DEVNULL,check=True)")
 (R/n).write_text(s);compile(s,str(R/n),'exec')
# Preserve the before-set membership and exact prior evidence for the named subset.
with (R/'prior-generation.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['request','prior_directory','prior_entries','prior_batch_rc'])
 for k in b['selected']:
  p=Path('/workspaces/kprog-raw/aframe161/gen')/k
  w.writerow([k,'present' if p.exists() else 'absent',','.join(x.name for x in p.iterdir()) if p.exists() else '',124])
print('prepared',len(b['selected']),'requests; pinned',git('rev-parse','--short','HEAD'))
