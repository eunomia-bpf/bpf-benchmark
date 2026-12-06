from pathlib import Path
import gzip,json,re,subprocess,datetime
repo=Path('/workspaces/repository'); raw=Path('/workspaces/kprog-raw/formal162')
out=repo/'kprog/formal/results/m5-m6-formal162-20261206'; out.mkdir(parents=True,exist_ok=True)
commits=[]
for name in ['fault','input','exit']:
 p=raw/(name+'-commit.log')
 if p.exists():
  match=re.search(r'commit.sh: pushed ([a-f0-9]+)',p.read_text())
  if match:
   h=match.group(1); desc=subprocess.check_output(['git','show','-s','--format=%s',h],cwd=repo,text=True).strip(); commits.append({'hash':h,'subject':desc})
old=json.loads((repo/'kprog/formal/results/m5-m6-formal161-20261206/application-counts.json').read_text())['after']
counts={}
for app in old:
 files=[p for p in (repo/'kprog/formal/KProgFormal/ClightRefinement').glob('*.lean') if app in p.name]
 counts[app]={'modules':len(files),'declarations':sum(len(re.findall(r'^\s*(?:private\s+)?theorem\s+',p.read_text(),re.M)) for p in files)}
statuses={}
for name in ['fault','fault2','fault3','fault4','input','input2','exit','exit2','exit3','exit4','exit5','exit6','exit7','exit8','closure162','full162','check162']:
 p=raw/(name+'.rc'); statuses[name]=int(p.read_text().strip()) if p.exists() else None
errors=[]
for name in ['closure162']:
 p=raw/(name+'.log')
 if p.exists():
  es=[x for x in p.read_text().splitlines() if x.startswith('error: KProgFormal/')]
  if es: errors.extend(es[:4]); break
next_step=(raw/'next-step.txt').read_text().strip() if (raw/'next-step.txt').exists() else 'Inspect the current ordered confirmation stage and continue from its first error.'
pids=(raw/'active-pids.txt').read_text().strip() if (raw/'active-pids.txt').exists() else 'No background jobs remain.'
added=removed=0
for c in commits:
 for row in subprocess.check_output(['git','show','--format=','--numstat',c['hash']],cwd=repo,text=True).splitlines():
  a,d,_=row.split('\t',2); added+=int(a); removed+=int(d)
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
(out/'application-counts.json').write_text(json.dumps({'before':old,'after':counts,'source_after':head,'basis':'Application-named ClightRefinement modules and theorem declarations; closure is recorded separately.'},indent=2)+'\n')
(out/'ordered-confirmation.json').write_text(json.dumps({'statuses':statuses,'first_errors':errors,'background':pids,'next_step':next_step},indent=2)+'\n')
(out/'migration.json').write_text(json.dumps({'commits':commits,'proof_lines':{'added':added,'removed':removed},'production_changes':0,'generated_programs':0,'checker_loads':0,'timing_runs':0,'new_admissions':0,'retained_witnesses':{'O1':4,'O2':1,'O4':1}},indent=2)+'\n')
lines=['Proof-only migration of the tag6 register-pointer branch, its null-comparison flag and the dependent load boundary.']
lines += [c['hash']+' '+c['subject'] for c in commits]
lines += [f'Proof changes: {added} additions / {removed} deletions.', 'Production changes: 0. Generated B: 0. Checker loads: 0. Timing runs: 0. New admissions: 0.',
 'Application inventory (modules/theorems), before -> after: '+'; '.join(a+' '+str(old[a]['modules'])+'/'+str(old[a]['declarations'])+' -> '+str(counts[a]['modules'])+'/'+str(counts[a]['declarations']) for a in old)+'.',
 'Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.',
 'Build statuses (0 pass, 1 fail, null no completed status): '+json.dumps(statuses)+'.']
if errors: lines += ['First failing obligation: '+errors[0]]
lines += [pids,'Next step: '+next_step,'Receipt: '+str(out.relative_to(repo))+'. Shared-tree proof-only task; no task worktree created.']
result='\n'.join(lines)+'\n'; (out/'result.md').write_text(result)
for d in [Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal162'),Path('/workspaces/.agent-state/kprog-lanes/coordinator/cxc/formal162')]:
 d.mkdir(parents=True,exist_ok=True); (d/'result.md').write_text(result)
for p in raw.iterdir():
 if p.is_file() and p.name!='write-receipt.py' and p.suffix in ['.log','.rc','.sh','.txt','.lean','.pid']:
  if p.suffix=='.log':
   with gzip.open(out/(p.name+'.gz'),'wb') as z: z.write(p.read_bytes())
  else: (out/p.name).write_bytes(p.read_bytes())
(out/'write-receipt.py').write_bytes(Path(__file__).read_bytes())
print('Receipt prepared:',out.relative_to(repo)); print('Commits:',len(commits)); print('Ordered stages:',{k:statuses[k] for k in ['closure162','full162','check162']}); print('First errors:',errors[:1])
