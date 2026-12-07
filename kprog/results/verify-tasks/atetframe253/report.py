from pathlib import Path
import datetime,json,shutil
R=Path('/workspaces/kprog-raw/atetframe253');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe253');D.mkdir(exist_ok=True)
state={'updated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pod_address':'10.42.1.20','port':20253,'source_commit':'1c62a4d15be89f6698fd9c7eccfff4d1d74d10ca','verify_commit':'c65d03ba6587a59916d4e33853e8757c12664b10','request':'post-JJoagQ','production_changes':0,'generations':0,'ordinary_loads':0,'claims':0,'diagnostics_requested':1,'worktree':'dropped; restored candidate saved by wt.sh','server_pid':int((R/'server.pid').read_text()),'collector_pid':int((R/'collector.pid').read_text()) if (R/'collector.pid').exists() else None,'relay':{s:(C/f'spark-relay/res/atetframe253-1.{s}').read_text()[-2000:] if (C/f'spark-relay/res/atetframe253-1.{s}').exists() else 'pending' for s in ['rc','out']}}
evidence=json.loads((R/'instruction-evidence.json').read_text()) if (R/'instruction-evidence.json').exists() else None
state['archive_received']=(R/'atetframe253-diagnostic-result.tar.gz').exists();state['full_run_coverage_validated']=bool(evidence and evidence['full_run_coverage_validated'])
if evidence:
 status='Whole-run capture collected; full coverage '+str(evidence['full_run_coverage_validated'])+'.'
 regions='\n'.join(f"P{g['P']}: {g['visits']} visits; "+', '.join(f"B{s['B']}={s['visits']} ({s['tail_unique_states']} distinct incoming states in rotating tail)" for s in g['sites']) for g in evidence['top_regions'])
 regions+='\nPrior B comparison: '+', '.join(f"P{x['P']} fc544ce3c9={x['fc544ce3c9_visits']}, 1c62a4d15b={x['1c62a4d15b_visits']}" for x in evidence['prior_B_comparison'])+'.'
 next_step='Read instruction-evidence.json restore_checkpoints and top_regions, including tail_state_differences. Select the next differing live value from this B only; restore 1c62a4d15b dependencies in a fresh wt.sh worktree on current master, preserve native semantics and the <=512-byte combined frame, record freeze evidence, implement, generate post-JJoagQ with that worktree gen.py under the 6 GB generation limit, bsame against retained B, claim/load/add each changed B once in a 16 GiB guest, and land only a named gain. Do not repeat this capture or the retained ordinary load.'
else:
 status='One exact-B whole-run diagnostic queued on spark1; capture results pending.'
 if (R/'diagnostic/identity.json').exists():
  ident=json.loads((R/'diagnostic/identity.json').read_text());status='Diagnostic returned; analysis requires attention: '+str(ident.get('failure'))+'; coverage '+str(ident.get('coverage_ok'))+'.'
 if (R/'collector-timeout').exists():status='Collection reached its 20-minute deadline; inspect the existing relay request and remote outputs before resuming.'
 regions='The three largest regions and restore checkpoint states remain unmeasured for this B. No next value-selection change has been chosen.'
 next_step='Read spark-relay/res/atetframe253-1.{rc,out}, raw collector.done and collector.log. Resume collection of this existing diagnostic without launching another one. Archive: /workspaces/kprog-raw/atetframe253/atetframe253-diagnostic-result.tar.gz; source-map.json and analyze.py are ready. If collection failed, inspect remote worker.log and guest.log at /home/yunwei37/kprog-verify/atetframe253, preserving all output. Once complete coverage and restore states exist, restore candidate 1c62a4d15b in a fresh current-master wt.sh task worktree, change the measured live value with native semantics retained and frame <=512 bytes, generate only post-JJoagQ, bsame, claim/load/add each changed B once in a 16 GiB guest, and land a named gain.'
text=f'''atetframe253: whole-run capture of post-JJoagQ at 1c62a4d15b

{status}
Production changes and production commits: zero; no landing. This session generated no B, made no index claims and performed no ordinary new load. The retained B at 1c62a4d15be89f6698fd9c7eccfff4d1d74d10ca remains refused: 16,777,217 processed instructions, stack 384 bytes, terminal B7878 / P0x190c. Verification source c65d03ba6587a59916d4e33853e8757c12664b10. Its B sha256 is 894c43c49c3e6f56bdebca929693363658ae3f40ebb0f5cb6ab859019f651be1. Earlier B verdicts stay recorded independently.

{regions}

The diagnostic uses the existing Spark B and checker, identity-checked with the unchanged kernel, in one 16 GiB KVM guest. The direct processing-loop observer is do_check+0xa4, event atetframe253_insn. A combined observer captures counters and a 1 GiB rotating state log during this single diagnostic. Full-run coverage requires 16,777,217 visits, sequence 0..16,777,216, zero gaps and zero trace overruns/drops. Incoming-state counts are scoped to the rotating log and do not represent complete-run state coverage. Raw state data are compressed after capture.

Local checks passed: combined observer and counter reader C compilation; synthetic B3/B43181 counts and sequence; guest shell syntax; Python compilation; all three HTTP input downloads; exact B7878/P0x190c mapping against this BTF. The durable source map covers 62,618 instruction slots. The task worktree was used to restore candidate dependencies and render its source map; wt.sh drop saves those paths and removes the worktree, with no production edit selected.

Named counts before -> after: Tetragon 0/1 -> 0/1. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Full application totals remain with the coordinator census.

Background: transfer server PID {state['server_pid']}; collector PID {state['collector_pid']}. Remote diagnostic PID is in spark-relay/res/atetframe253-1.out and /home/yunwei37/kprog-verify/atetframe253/worker.pid; guest.pid and worker.log are in that remote directory. Expected archive /workspaces/kprog-raw/atetframe253/atetframe253-diagnostic-result.tar.gz; expected finish 5-15 minutes after relay launch. The finite collector allows 20 minutes from startup, analyzes once, commits the resulting receipt, and stops only this task's server. Handoff state includes relay acknowledgment. A timeout is recorded separately.

Exact next step: {next_step}

Blocker to the next lowering change: complete own-B visit counts and restore-state evidence are required; the ordinary log does not contain them. No timing or paper work.
'''
if evidence:text=text.replace('Blocker to the next lowering change: complete own-B visit counts and restore-state evidence are required; the ordinary log does not contain them.','Remaining work: select and implement the measured change; its ordinary comparison and verdict have not been generated.')
for p in [R/'result.md',C/'cx/atetframe253/result.md',D/'README.md',D/'result.md']:p.write_text(text)
(R/'handoff-state.json').write_text(json.dumps(state,indent=2)+'\n')
for n in ['count_trace.c','count_load.c','diagnose.py','server.py','analyze.py','map_b.py','map_source.py','report.py','collector.py','synthetic-counts.json','handoff-state.json','source-map.json','instruction-evidence.json','complete-instruction-counts.json.gz','vlog.txt','worktree-drop.log']:
 if (R/n).exists():shutil.copyfile(R/n,D/n)
if (R/'diagnostic').exists():
 for n in ['identity.json','counters.json','trace-stats.txt','counter.log']:
  if (R/'diagnostic'/n).exists():shutil.copyfile(R/'diagnostic'/n,D/n)
print(status)
