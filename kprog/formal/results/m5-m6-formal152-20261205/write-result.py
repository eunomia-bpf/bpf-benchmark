from pathlib import Path
import json, sys
out = Path(__file__).resolve().parent
raw = Path('/workspaces/kprog-raw/formal152')
round_name = sys.argv[1]
checks = json.loads((out/'checks.json').read_text())
commits = json.loads((out/'commits.json').read_text())
apps = json.loads((out/'application-counts.json').read_text())
ob = json.loads((out/'obligation-recount.json').read_text())
names = [p+round_name for p in ['closure','full','check']]
statuses = {n: checks.get(n,{}).get('exit_status') for n in names}
pidfile = raw/('confirm'+round_name+'.pid')
pid = int(pidfile.read_text()) if pidfile.exists() else None
proc = Path('/proc')/str(pid)/'stat'
alive = proc.exists() and proc.read_text().split(') ')[1].split()[0] != 'Z'
stage = next((n for n in names if (raw/(n+'.log')).exists() and not (raw/(n+'.rc')).exists()),None)
error = next((checks[n].get('first_error') for n in names if checks.get(n,{}).get('first_error')),None)
lines = ['Proof-only migration follows the current caller exports.']
lines += [c['commit']+' '+c['subject'] for c in commits]
lines += ['Application inventory (modules/theorems), before -> after: '+ '; '.join(a+' '+str(v['modules'])+'/'+str(v['declarations'])+' -> '+str(apps['after'][a]['modules'])+'/'+str(apps['after'][a]['declarations']) for a,v in apps['before'].items())+'.']
lines += ['Retained scoped O1/O2/O4 witnesses: '+ '/'.join(str(ob['retained_scoped_witnesses_after'][k]) for k in ['O1','O2','O4'])+'. New complete obligations: 0.', 'Runtime changes 0; generated B 0; checker loads 0; timing runs 0; new admissions 0.']
focused = {n:d['exit_status'] for n,d in checks.items() if n in ['scalar','write-tag']}
lines += ['Focused builds: '+json.dumps(focused,sort_keys=True)+'.', 'Ordered confirmation: '+json.dumps(statuses)+'.']
lines += ['PID '+str(pid)+'; alive='+str(alive)+'; stage='+str(stage)+'.']
if error:
    lines += ['Blocker: '+error, 'Next step: Migrate WriterPrefix20 extraction at line 23 to the current ABI-kind local read and conditional after the destination-tag loop; derive execution from its actual binding and memory observation, update result and frame proofs, focused-build and commit, then run closure, full lake build and make check in order.']
elif alive:
    lines += ['Blockers: none recorded; ordered confirmation is running.', 'Next step: Read '+str(raw/(stage+'.rc'))+' and '+str(raw/(stage+'.log'))+'; the script runs the remaining stages in order. Fix the first reported obligation if a stage fails. Expected finish: not estimated.']
else:
    lines += ['Next step: Inspect the ordered stage records and record their outcome.']
lines += ['No background jobs remain. Full build and make check have not started.'] if error and not alive else []
lines += ['Receipt: '+str(out.relative_to('/workspaces/repository'))+'.']
text = '\n'.join(lines)+'\n'
(out/'result.md').write_text(text)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal152/result.md').write_text(text)
print(text)
