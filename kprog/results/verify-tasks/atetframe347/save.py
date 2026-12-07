from pathlib import Path
import json,shutil,subprocess,datetime
R=Path('/workspaces/kprog-raw/atetframe347');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe347');D.mkdir(parents=True,exist_ok=True)
def save(state):
 evidence=json.loads((R/'instruction-evidence.json').read_text()) if (R/'instruction-evidence.json').exists() else {}
 status=evidence.get('status');accepted=status=='accepted';after='1/1 candidate; landing pending' if accepted else '0/1'
 if accepted: nxt='Restore the saved atetframe340 candidate chain in a fresh wt.sh task worktree, add current freeze-open.tsv evidence rows, resolve against master, and land with wt.sh land. The candidate verdict is retained; generate and load zero accepted requests.'
 elif status=='refused': nxt='Read instruction-evidence.json and vlog.txt once. Restore the saved atetframe340 candidate chain in a fresh wt.sh task worktree and change the next native value at the measured instruction while preserving full-width native semantics and NZCV. Generate only post-BZEDvA, record frames, compare with bsame.py, and claim/load a different B once if the rounded chain is at most 512 B.'
 elif status: nxt='Resolve the recorded load error before the first checker invocation; inspect the preserved Spark guest log, keep this observation, and consult the verdict index before any load.'
 else: nxt='Read completion-state.json and completion.done. The existing atetframe347 claim belongs to the submitted first checker invocation. Collect its output before any new claim or load. The detached collector indexes the result and updates this receipt.'
 jobs={}
 for name in ['load-server','completion']:
  p=R/(name+'.pid')
  if p.exists():jobs[name]=p.read_text().strip()
 relay=C/'spark-relay/res/atetframe347-1.out'
 if relay.exists():jobs['spark-worker']=relay.read_text().strip()
 st=dict(state=state,status=status,next=nxt,jobs=jobs,updated=datetime.datetime.now(datetime.timezone.utc).isoformat())
 (R/'completion-state.json').write_text(json.dumps(st,indent=2)+'\n')
 lines=['atetframe347: first checker invocation for post-BZEDvA.','',f'State: {state}.', '', 'Prepared archive: /workspaces/kprog-raw/atetframe344/atetframe344-001-input.tar.gz; runtime prefix kprog-raw/atetframe344; phase atetframe344-001; fresh Spark directory /home/yunwei37/kprog-verify/atetframe347; 16 GiB guest. Pod address 10.42.1.20 was read for this launch. Lookup returned match=false and claim returned reserved, exit 1. The earlier atetframe342 load-error observation remains preserved.','', 'Candidate production f48d41c661; generated source 38d9aa56e153c2cefb166d5474210499176a434e; saved chain /workspaces/kprog-raw/atetframe340/candidate-commits.txt. B is unchanged from the prepared archive (retained bsame digest d4d5ff48dbefbedcf3e010ba00af454a7990e38d2e8e814be80a0cb72ad2e05d). Direct frame 472 B; rounded chain 480 B. This task makes no production change and performs no generation. The archived verify_guest.py hash is 5f2243a444c04d8624817d02b8d9ebf654d03d5c41fafe189857874c2f9601e7; the path last changed at 42fcceacadeccb063f960d8a1beeaca6b036c403. verify-b sha256 3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c.','',f'Named counts before -> after: Tetragon 0/1 -> {after}; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application-wide counts belong to the coordinator census.']
 if evidence:lines.extend(['',f"Verdict: {status}; processed {evidence.get('processed')}; first refusal {json.dumps(evidence.get('first_refusal'))}; jumps {evidence.get('jumps')}. Earlier f18d24b0de: B94715/P0x1b64, processed 3700962. Each verdict stays with its B and source commit."])
 lines.extend(['',f'Background PIDs: {json.dumps(jobs)}. Expected output /workspaces/kprog-raw/atetframe347/atetframe344-001-result.tar.gz and completion-state.json. The transfer server and collector have 30-minute deadlines after launch; the relay normally dispatches in about 30 seconds, and guest completion depends on the checker.', '', 'Next: '+nxt, '', 'Blocker: '+('the checker result is pending.' if not status else 'none for collection; the next production step is recorded above.')])
 text='\n'.join(lines)+'\n'
 (R/'result.md').write_text(text);(C/'cx/atetframe347/result.md').write_text(text);(D/'README.md').write_text(text)
 for name in ['claim.json','claim.rc','post-BZEDvA.context.json','transfer.json','load.py','load-server.py','collect.py','completion-state.json','instruction-evidence.json','load-results.json','vlog.txt','index-add.stdout','index-add.stderr']:
  p=R/name
  if p.exists():shutil.copyfile(p,D/name)
 for source,name in [(Path('/workspaces/kprog-raw/atetframe342/candidate-frame-chain.json'),'candidate-frame-chain.json'),(Path('/workspaces/kprog-raw/atetframe344/transfer-evidence.json'),'transfer-evidence.json')]:shutil.copyfile(source,D/name)
 for name in ['save.py','finish.py']:
  if (R/name).exists():shutil.copyfile(R/name,D/name)
 (R/'receipt-message.txt').write_text('Record post-BZEDvA first checker invocation and retained evidence\n')
 files=[str(p.relative_to('/workspaces/repository')) for p in D.iterdir() if p.is_file()]
 with (R/'receipt-commit.log').open('a') as log:
  p=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe347',str(R/'receipt-message.txt'),*sorted(files)],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError('receipt commit exit '+str(p.returncode))
if __name__=='__main__':save('first checker invocation reserved; Spark relay submitted')
