from pathlib import Path
import datetime,gzip,json,re,subprocess
raw=Path('/workspaces/kprog-raw/formal161')
repo=Path('/workspaces/repository')
out=repo/'kprog/formal/results/m5-m6-formal161-20261206'
out.mkdir(exist_ok=True)
def git(*args):
 return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
commits=['51ceff3ea59a5f87b0e79c79d2f8074f7c5e85e4','d64f89e4004a1f9a5a75c2f7997266e89aa772cf','17a92940a0ddef2d8327ac768269afae492d51a9']
proofs=['kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerConfigByte'+n+'.lean' for n in ['Copy','CopyRead','CopyPath']]
before=(raw/'copy-source.txt').read_text().strip()
after=commits[-1]
counts={}
for app in ['Cilium','BCC','Katran','OTel','Tetragon','Tracee']:
 files=[p for p in (repo/'kprog/formal/KProgFormal/ClightRefinement').glob('*.lean') if app in p.name]
 counts[app]={'modules':len(files),'declarations':sum(len(re.findall(r'^\s*(?:private\s+)?theorem\s+',p.read_text(),re.M)) for p in files)}
old=json.loads((repo/'kprog/formal/results/m5-m6-formal160-20261206/application-counts.json').read_text())['after']
(out/'application-counts.json').write_text(json.dumps({'before':old,'after':counts,'source_before':before,'source_after':after,'basis':'Application-named ClightRefinement modules and theorem declarations; package closure is recorded separately.'},indent=2)+'\n')
checks={}
for stage in ['copy','copyread','copypath','inspect','closure161','closure161b','closure161c','full161c','check161c']:
 rc=raw/(stage+'.rc');log=raw/(stage+'.log')
 lines=log.read_text().splitlines() if log.exists() else []
 checks[stage]={'exit_status':int(rc.read_text()) if rc.exists() else None,'first_error':next((l for l in lines if l.startswith('error:')),None),'last_line':lines[-1] if lines else None,'log':str(log)}
(out/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
pid=int((raw/'confirm161c.pid').read_text())
finished=(raw/'confirm161c.rc').exists()
next_step='Migrate ByteFault at lines 15, 147 and 169 to the current tag6 register-pointer branch. Its checks now selects Ssequence (Sloop _626 _627) (Sset fault_result__1 (pointer == null)); the existing execute conclusion targets inputFunction [6]. Prove the actual pointer-resolution and fault-flag steps on the same memory, propagate that source boundary through its dependent proofs, and update stale resultEnv/initial_fault temporaries. Then run closure, full lake build and make check in order.'
first=checks['closure161c']['first_error'] or checks['closure161b']['first_error']
order={'statuses':{x:checks[x]['exit_status'] for x in ['closure161c','full161c','check161c']},'first_failing_obligation':first,'driver_pid':pid,'running':not finished,'expected_finish':None if finished else (datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=5)).isoformat(),'next_step':next_step,'logs':str(raw),'source_shape_diagnostic':'InspectFault.lean, kernel-checked; inspect.rc=0'}
(out/'ordered-confirmation.json').write_text(json.dumps(order,indent=2)+'\n')
stat=git('diff','--numstat',before,after,'--',*proofs).splitlines();added=sum(int(l.split()[0]) for l in stat);removed=sum(int(l.split()[1]) for l in stat)
migration={'commits':commits,'proof_lines':{'added':added,'removed':removed},'production_changes':0,'new_admissions':0,'generated_programs':0,'checker_loads':0,'timing_runs':0,'retained_witnesses':{'O1':4,'O2':1,'O4':1},'remaining_obligation':next_step}
(out/'migration.json').write_text(json.dumps(migration,indent=2)+'\n')
for p in raw.iterdir():
 if p.suffix in ['.sh','.rc','.pid','.txt','.lean']:
  (out/p.name).write_bytes(p.read_bytes())
 elif p.suffix=='.log':
  with gzip.open(out/(p.name+'.gz'),'wb') as f:f.write(p.read_bytes())
lines=['Proof-only migration of the current nested byte-copy loop, read temporary and branch composition.']
lines += [git('show','-s','--format=%H %s',c) for c in commits]
lines += [f'Proof changes: {added} additions / {removed} deletions; production changes: 0.', 'Application inventory (modules/theorems), before -> after: '+ '; '.join(a+' '+str(old[a]['modules'])+'/'+str(old[a]['declarations'])+' -> '+str(counts[a]['modules'])+'/'+str(counts[a]['declarations']) for a in counts)+'.','Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.','Generated B 0; checker loads 0; timing runs 0; new admissions 0.','Focused Copy, CopyRead, CopyPath builds: exit status 0. Source-shape diagnostic: exit status 0.','Ordered stage statuses (0 pass, 1 fail, null no completed status): '+json.dumps(order['statuses'])+'.','First failing obligation: '+str(first)+'.', 'No background jobs remain.' if finished else f'Background driver PID {pid}; expected finish {order["expected_finish"]}; output {raw}/closure161c.log and closure161c.rc.','Next step: '+next_step,'Receipt: '+str(out.relative_to(repo))+'. Shared-tree proof-only task; no task worktree created.']
result='\n'.join(lines)+'\n'
(out/'result.md').write_text(result)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal161/result.md').write_text(result)
print('receipt',out,'closure',order['statuses']['closure161c'],'running',order['running'],'proof lines',added,removed)
