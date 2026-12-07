from pathlib import Path
import json,shutil,subprocess,sys,fcntl
R=Path('/workspaces/kprog-raw/agenerr195');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');S=Path('/workspaces/repository');D=S/'kprog/results/verify-tasks/agenerr195'
with (R/'receipt.lock').open('a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 complete=(R/'diagnostic.done').exists();error=(R/'diagnostic.error').read_text() if (R/'diagnostic.error').exists() else None
 evidence=json.loads((R/'instruction-evidence.json').read_text());evidence['diagnostic_state']='complete' if complete else 'error' if error else 'relay-pending'
 pids={n:int((R/(n+'.pid')).read_text()) for n in ['server','collector']} if not complete else {}
 series=[];heads=[]
 if complete:
  totals=json.loads((R/'head-totals.json').read_text());series=[v['total_loop_head_visits'] for v in totals]
  h=json.loads((R/'loop-head-evidence.json').read_text());heads=[{'B':v['B'],'P':v['P'],'visits':v['call_records'],'varying_native_cells':{k:len(w) for k,w in v['within_reference_differing'].items()}} for v in h['heads']]
  evidence.update(head_visit_series=series,heaviest_heads=heads)
 (R/'instruction-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
 nextstep=('Read loop-head-evidence.json, select the next measured native value at the heaviest head, and implement its exact representation with native flags retained in a fresh task worktree. Generate only post-xKDiTz, compare with the retained agenerr194 B using bsame.py, record frames, and use vindex before the first load of a different B. Land only on the named gain.' if complete else 'Collect the already submitted diagnostic agenerr195-1. The collector analyzes it once and commits the completed evidence. Read diagnostic.done or diagnostic.error before continuing; do not resubmit this capture and do not repeat the ordinary load. Then select the next measured native value and implement its exact lowering in a fresh task worktree.')
 text='Tracee post-xKDiTz: consumed-capacity candidate diagnostic\n\n'
 text+='Candidate ce148f32982bddb5c75a55a8a38d68a0d3321f4d remains refused: B45576, native copy-loop label P0x40fc (preceding native subtraction P0x40f8), processed 16,777,217; predecessor beccfc5588: B41166 / P0x3bf0 / 16,777,217. Rounded call chain 448 B. The ordinary load is retained and was not repeated. Generation and verification source: ce148f32982bddb5c75a55a8a38d68a0d3321f4d.\n\n'
 text+='Diagnostic state: '+evidence['diagnostic_state']+'. '
 if complete:text+='Total head visits '+str(series)+'. Heaviest heads '+str(heads)+'.\n\n'
 else:text+='Relay request /workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/agenerr195-1.sh is submitted to spark1; no response has arrived. Background PIDs '+str(pids)+'. Expected output /workspaces/kprog-raw/agenerr195/agenerr195-diagnostic-result.tar.gz and diagnostic.done; expected completion within about five minutes after relay dispatch.\n\n'
 text+='Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications retain their counts; none generated or loaded.\n\n'
 text+='No new production candidate was made before the measurement. The task worktree was saved and dropped; its restoration of ce148f3298 is retained under /workspaces/kprog-raw/worktrees-saved/kprog-agenerr195-20261207T211101Z. Predecessor server 2009614 has exited. The capture server stops automatically after collection.\n\nNEXT: '+nextstep+'\nBlocker: '+('The named request remains refused.' if complete else 'Spark relay has not yet dispatched the diagnostic request.')+'\n'
 if error:text+='Diagnostic error: '+error+'\n'
 for p in [R/'result.md',C/'cx/agenerr195/result.md'] :p.write_text(text)
 D.mkdir(exist_ok=True,parents=True);(D/'README.md').write_text(text)
 names=['instruction-evidence.json','first-refusal.json','retained-vlog.txt','receipt.py','analyze.py','analyze-heads.py','map_candidate.py','collect-diagnostic.py','diagnose.py','loop-sites.json','result.md']
 if complete:names+=['head-totals.json','loop-head-evidence.json','head-comparison.json','histogram.json']
 for n in names:shutil.copyfile(R/n,D/n)
 message=R/'receipt-message.txt';message.write_text('Record consumed-capacity candidate '+('diagnostic states' if complete else 'refusal and pending state capture')+'\n')
 paths=[str((D/n).relative_to(S)) for n in ['README.md']+names]
 with (R/'receipt-commit.log').open('a') as out:rc=subprocess.run(['bash',str(C/'csub/commit.sh'),'agenerr195',str(message),*paths],stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT).returncode
 print('receipt commit exit',rc,'diagnostic',evidence['diagnostic_state'])
