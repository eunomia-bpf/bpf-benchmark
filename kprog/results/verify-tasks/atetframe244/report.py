from pathlib import Path
import json,shutil,datetime
R=Path('/workspaces/kprog-raw/atetframe244');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe244');D.mkdir(exist_ok=True)
state={'updated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pod_address':'10.42.1.20','port':20244,'request':'post-JJoagQ','source_commit':'fc544ce3c9339fdd8dfb99e28fe6af62183748fd','verify_commit':'c65d03ba6587a59916d4e33853e8757c12664b10','production_changes':0,'generations':0,'ordinary_loads':0,'claims':0,'worktree':None,'server_pid':int((R/'server.pid').read_text()),'collector_pid':int((R/'collector.pid').read_text()) if (R/'collector.pid').exists() else None,'relay':{}}
for i in [1,2]:
 state['relay'][str(i)]={s:(C/f'spark-relay/res/atetframe244-{i}.{s}').read_text()[-2000:] if (C/f'spark-relay/res/atetframe244-{i}.{s}').exists() else 'pending' for s in ['rc','out']}
evidence=json.loads((R/'instruction-evidence.json').read_text()) if (R/'instruction-evidence.json').exists() else None
state['archive_received']=(R/'atetframe244-diagnostic-result.tar.gz').exists();state['full_run_coverage_validated']=evidence and evidence['full_run_coverage_validated']
if evidence:
 status='Full-run counters collected.' if evidence['full_run_coverage_validated'] else 'Returned observer data do not establish complete-run coverage.'
 regions='\n'.join(f"P{g['P']}: {g['visits']} visits; leading sites "+', '.join(f"B{s['B']}={s['visits']} ({s['tail_unique_states']} retained-tail incoming states)" for s in g['sites']) for g in evidence['top_regions'])
 next_step='Inspect instruction-evidence.json top_regions and their retained-tail incoming-state differences. In a fresh current-master wt.sh worktree, restore the fc544ce3c9 candidate chain, implement a source-proven reduction in the largest measured region while preserving P semantics and the <=512-byte combined frame, record freeze evidence, regenerate only post-JJoagQ, bsame against the retained object, claim/load/add each changed B once, and land only a named gain. Do not repeat this diagnostic or the retained ordinary load.'
else:
 status='One whole-run diagnostic is queued through spark1 relay; launch acknowledgment and archive are pending.'
 regions='The three whole-run regions and incoming-state comparison await that capture. No compiler change has been selected.'
 next_step='Read spark-relay/res/atetframe244-{1,2}.{rc,out} and /workspaces/kprog-raw/atetframe244/collector.done. If the archive has arrived, use the prepared analyzer once (analysis.exit records whether it ran). If capture is running, resume collection without launching another diagnostic. After complete coverage, implement a source-proven reduction in its largest measured region in a fresh current-master wt.sh worktree from the fc544ce3c9 candidate chain; preserve P semantics and <=512-byte frames, regenerate only post-JJoagQ, bsame, claim/load/add each changed B once, then land a named gain.'
text=f'''atetframe244: whole-run counters for post-JJoagQ

{status}
Production changes: zero; production commits and landing: none. Retained B at fc544ce3c9339fdd8dfb99e28fe6af62183748fd remains refused at 16,777,217 processed instructions, stack 400 bytes, last B40994 / P0x191c. Verification source c65d03ba6587a59916d4e33853e8757c12664b10. No generation, ordinary new load or index claim was issued.

{regions}

Observer setup: unchanged retained B, checker and kernel; identity assertions precede the diagnostic. A 16 GiB KVM guest uses the direct do_check+0xa4 processing-loop observer. Its event name comes from one shared setting. Collection records failed setup separately; event-removal failure is recorded after the syscall and trace statistics. Coverage requires all 16,777,217 visits, sequence 0..16,777,216, zero gaps and zero trace overruns/dropped events. Counts cover 55,966 instruction slots, including zero-visit slots. Incoming states are compared only where present in the retained rotating tail; their coverage is stated in the evidence.

Local validation: C compilation, observer synthetic counters at B3/B43181, guest shell syntax, all three HTTP inputs and exact B40994/P0x191c source mapping passed. Durable source-map.json permits analysis without the predecessor's compiler scratch.

Counts before -> after: named Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census; no census ran.

Background: transfer server PID {state['server_pid']}; collector PID {state['collector_pid']}. Remote PID is returned in spark-relay/res/atetframe244-1.out and stored at /home/yunwei37/kprog-verify/atetframe244/worker.pid; remote worker.log and guest.pid stay there. Expected output /workspaces/kprog-raw/atetframe244/atetframe244-diagnostic-result.tar.gz; expected finish 5-15 minutes after relay launch. The finite collector runs for 20 minutes after startup, analyzes an arriving archive once, commits the collection receipt, and stops only this task's transfer server. It records a timeout if no archive arrives. No task worktree exists.

Exact next step: {next_step}

Current constraint: no whole-run output yet, so choosing a production change depends on collection. Raw outputs and scripts: /workspaces/kprog-raw/atetframe244/. Relay state and PIDs: handoff-state.json. No performance or paper work was performed.
'''
if evidence:text=text.replace('Current constraint: no whole-run output yet, so choosing a production change depends on collection.','Current constraint: the compiler change and its ordinary verdict remain to be completed.')
for p in [R/'result.md',C/'cx/atetframe244/result.md',D/'result.md',D/'README.md']:p.write_text(text)
(R/'handoff-state.json').write_text(json.dumps(state,indent=2)+'\n')
for n in ['analyze.py','diagnose.py','count_trace.c','count_load.c','server.py','report.py','collector.py','synthetic-counts.json','handoff-state.json','source-map.json','instruction-evidence.json','complete-instruction-counts.json.gz','vlog.txt']:
 if (R/n).exists():shutil.copyfile(R/n,D/n)
if (R/'diagnostic').exists():
 for n in ['identity.json','counters.json','trace-stats.txt','counter.log']:
  if (R/'diagnostic'/n).exists():shutil.copyfile(R/'diagnostic'/n,D/n)
print(status)
