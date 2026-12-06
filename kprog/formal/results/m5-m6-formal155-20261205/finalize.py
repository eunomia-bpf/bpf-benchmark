from pathlib import Path
import json, datetime, subprocess
out=Path(__file__).resolve().parent
raw=Path('/workspaces/kprog-raw/formal155')
root=Path('/workspaces/repository')
subprocess.run(['python3',str(out/'receipt.py')],check=True,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
checks=json.loads((out/'checks.json').read_text())
commits=json.loads((out/'commits.json').read_text())
pid=int((raw/'confirm155d.pid').read_text())
running=subprocess.run(['kill','-0',str(pid)],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0
order=['closure155d','full155','check155']
states={k:checks[k]['exit_status'] for k in order}
first=next((checks[k]['first_error'] for k in order if checks[k]['exit_status'] not in [None,0]),None)
nextstep=('Read closure155d.rc and its first error; if it passes, inspect full155.rc and check155.rc. Migrate the next first failing obligation and restart ordered confirmation, or record all three passing stages.' if running else 'Inspect Arm64CiliumCallerMOVSTPTag19.after and migrate Arm64CiliumCallerMOVSTPScalar19.parts at line 17 to its actual scalar-materialization subtree, including the normalized tag and original SP/return conditional. Update its execution, value and frame proofs, focused-build and commit; restart closure, full lake build and make check in order.')
if all(x==0 for x in states.values()): nextstep='Ordered confirmation is complete; continue the coordinator proof-migration queue.'
s='Proof-only migration follows the current caller export.\n'
s+='\n'.join(x['commit']+' '+x['subject'] for x in reversed(commits))+'\n'
s+='Proof changes: 129 additions / 129 deletions; production changes: 0. Four proof commits pushed.\n'
s+='Application inventory (modules/theorems), before -> after: Cilium 568/4735 -> 568/4735; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.\n'
s+='Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.\nGenerated B 0; checker loads 0; timing runs 0; new admissions 0.\n'
s+='Focused builds pass: second offset 949 jobs; numeric offset 950; word reader 951; tag reader 952.\n'
s+='The second-offset input prefix retains 25 steps (30 with first-store exit/selection); numeric offset retains 44 steps. Reader executions and complete environment frames follow the current export.\n'
s+='closure155 exited 1 at SecondOffsetNumeric.lean:68:103; closure155b at Word19.lean:68:69; closure155c at Tag19.lean:62:85. Their migrated proofs pass focused builds.\n'
s+='Ordered stage statuses (0 pass, 1 fail, null no completed status): '+json.dumps(states)+'.\n'
if first:s+='First failing obligation: '+first+'\n'
s+=('Background driver PID '+str(pid)+' is running; expected closure finish within several minutes, with full155 and check155 following only on success.\n' if running else 'No background jobs remain; ordered driver PID '+str(pid)+' exited.\n')
s+='Raw logs and statuses: /workspaces/kprog-raw/formal155/{closure155d,full155,check155}.{log,rc}.\n'
s+='Next step: '+nextstep+' Preserve every existing run.\n'
s+='Receipt: kprog/formal/results/m5-m6-formal155-20261205. No task worktree created for this proof-only task.\n'
(out/'result.md').write_text(s)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal155/result.md').write_text(s)
x=json.loads((out/'ordered-confirmation.json').read_text());x.update(recorded_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),driver_pid=pid,running=running,command='bash /workspaces/kprog-raw/formal155/confirm155d.sh',order=order,checks=checks);(out/'ordered-confirmation.json').write_text(json.dumps(x,indent=2)+'\n')
x=json.loads((out/'migration.json').read_text());x['tag19']=dict(old_selector='___a64_l_reg__69',new_selector='___a64_l_reg__70',old_temporaries=[13644,13645,542],new_temporaries=[14276,14277,564]);x['focused_jobs']['tag19']=952;(out/'migration.json').write_text(json.dumps(x,indent=2)+'\n')
print(json.dumps(dict(statuses=states,running=running,pid=pid,first_error=first)))
