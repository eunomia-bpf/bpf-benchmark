from pathlib import Path
import json,csv,shutil,subprocess,datetime
R=Path('/workspaces/kprog-raw/xframe30');OLD=Path('/workspaces/kprog-raw/xframe29');W=Path('/var/tmp/kprog-worktrees/kprog-xframe29');M=Path('/workspaces/repository');D=R/'receipt';D.mkdir(exist_ok=True)
def git(*a):return subprocess.check_output(['git','-C',str(W),*a],text=True,stdin=subprocess.DEVNULL).strip()
state=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),worktree=str(W),worktree_task='xframe29',source_commit=git('rev-parse','HEAD'),verify_commit=git('log','-1','--format=%H','--','kprog/verify'),inherited_generation_exit=(OLD/'generate.exit').read_text().strip() if (OLD/'generate.exit').exists() else None,promotion_generation_exit=(R/'generate.exit').read_text().strip() if (R/'generate.exit').exists() else None,promotion_started=(R/'generate.pid').exists(),production_landed=False)
state['processes']=subprocess.check_output(['ps','-eo','pid,ppid,stat,etime,rss,args'],text=True,stdin=subprocess.DEVNULL)
state['all_process_lines']=state['processes'].splitlines()
state['processes']='\n'.join(x for x in state['processes'].splitlines() if ('xframe29' in x or 'xframe30' in x) and ('gen.py ' in x or 'generate' in x or 'verifier_shaping.py ' in x or 'run_guest.sh' in x or 'load-pilots.py' in x))
lines=state.pop('all_process_lines');owned={3826369,3826371,3826465}
for base in [R,OLD]:
 for name in ['generate.pid','load-pilots.pid']:
  p=base/name
  if p.exists():owned.add(int(p.read_text().strip()))
for _ in range(8):
 for line in lines:
  cells=line.split(None,5)
  if len(cells)>2 and cells[0].isdigit() and int(cells[1]) in owned:owned.add(int(cells[0]))
state['owned_process_tree']='\n'.join(line for line in lines if line.split() and line.split()[0].isdigit() and int(line.split()[0]) in owned)
(D/'state.json').write_text(json.dumps(state,indent=2))
(D/'source.patch').write_text(subprocess.check_output(['git','-C',str(W),'diff','cf4b3148cb','--','kprog/verifier_shaping.py','kprog/verifier_range_shaping.h'],text=True,stdin=subprocess.DEVNULL))
for name in ['frame-slots.py','frame-slots.log','enrich-slots.py','frame-summary.json','frame-inputs.json','post-MtIuQx-slots.tsv','post-6yvtCV-slots.tsv','promotion.patch','duplicate-attempt.json','source-commit.txt','generate-promotion.sh','load-pilots.py','pilots.tsv']:
 if (R/name).exists():shutil.copyfile(R/name,D/name)
shutil.copyfile(M/'kprog/results/verify-tasks/xframe29/frame-causes.tsv',D/'frame-causes.tsv')
for base,prefix in [(OLD,'inherited-'),(R,'promotion-')]:
 for name in ['generate.exit','generate.log','generate.pid','load.exit','load-pilots.log','verify-source.json','load-retained-attempt.py','vlog-summary.tsv']:
  if (base/name).exists():shutil.copyfile(base/name,D/(prefix+name))
 for f in (base/'decisions').glob('*.json'):shutil.copyfile(f,D/(prefix+f.name))
with (D/'application-counts.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['application','before_accepted','before_refused','after_accepted','after_refused']);w.writerows([['tracee',0,18,0,18],['tetragon',0,14,0,14]])
print(json.dumps({k:v for k,v in state.items() if k not in ['processes','owned_process_tree']}))
