from pathlib import Path
import json,shutil
R=Path('/workspaces/kprog-raw/atetframe227');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');dest=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe227');dest.mkdir(parents=True,exist_ok=True)
e=json.loads((R/'diagnostic-summary.json').read_text()) if (R/'diagnostic-summary.json').exists() else None
valid=bool(e and e.get('full_run_coverage_validated'))
relay={s:(C/f'spark-relay/res/atetframe227-1.{s}').read_text()[-4000:] if (C/f'spark-relay/res/atetframe227-1.{s}').exists() else 'pending' for s in ['rc','out']}
pids={n:(R/(n+'.pid')).read_text().strip() for n in ['server','collector'] if (R/(n+'.pid')).exists()}
state='complete counters collected' if valid else 'diagnostic collection outcome requires inspection' if e else 'direct processing-loop diagnostic dispatched; collection pending'
next_step=('Use instruction-evidence.json top_native_groups and source_groups to choose one measured, frame-neutral equivalent lowering from e15887d196 in a fresh wt.sh worktree on current master. Generate only post-BZEDvA, measure frame <=512 B, compare with bsame.py, claim/load/add each changed eligible B once outside generation limits, and land a named gain.' if valid else 'Read relay atetframe227-1.rc/out, collector-state.json, analysis.exit, diagnostic-summary.json and diagnostic/worker.error or guest.log. Preserve the completed diagnostic; do not issue another ordinary load or blindly restart a worker whose guest.log exists. If collection alone failed, recover its existing archive from /home/yunwei37/kprog-verify/atetframe227. After complete coverage, use measured native instruction groups for one frame-neutral compiler change from e15887d196, generate only post-BZEDvA, compare, claim/load/add eligible changed B once, and land a named gain.')
text=f'''post-BZEDvA diagnostic collection recovery

The atetframe224 collector reached its deadline without an archive. Relay inspections atetframe224-1 and -2 show the Spark worker ended at gzip.open with PermissionError for the root-owned diagnostic/kallsyms.txt.gz path. Its guest log independently records an out-of-memory termination of verify-b (anon-rss 1595636 kB) near guest time 376.794630. The worker did not build or upload its result archive. The partial trace-counts.json and 105421748-byte instruction-trace.txt.gz remain on Spark under /home/yunwei37/kprog-verify/atetframe222/ws/kprog-raw/atetframe222/diagnostic. These are preserved evidence, not a complete instruction distribution.

B at e15887d196cd9c13a3fbf73867784e1094d76e8d retains its indexed refusal: frame 504 B; processed 16777217; first refusal B231568 / P0x598. No compiler transformation was selected from that terminal instruction.

This step reuses aframe242's successful direct do_check+0xa4 processing-loop observer on the identical unchanged kernel Image. It records instruction index and successive processing count and filters the event to the diagnostic syscall. A native streaming reader replaces the predecessor Python verbose-line observer and full register-state capture. Capacity 262144 exceeds all 233074 instruction slots. Assertions pin B digest 080cf04b69029a8cbba1053c21a693bce8733013234fac03ce83d07e332e559e, checker digest and source commit. The guest has 16 GiB, outside the generation-only memory limit. All predecessor evidence stays in place. The diagnostic leaves the ordinary indexed verdict unchanged.

Local checks: Python parsing passed; native reader test covered B3 and B233073, exact totals and contiguous sequence 0..2. Full-run coverage requires 16777217 visits, sequence 0..16777216, zero gaps and zero trace drops/overruns. Setup errors are archived separately. Output archiving writes to the host-owned task directory and does not compress into root-owned capture directories.

Status: {state}.
Workspace PIDs: {json.dumps(pids)}. Relay state: {json.dumps(relay)}.
Spark worker PID is in relay res/atetframe227-1.out and /home/yunwei37/kprog-verify/atetframe227/worker.pid; worker.log and guest.log remain beside it. Output is /workspaces/kprog-raw/atetframe227/atetframe227-diagnostic-result.tar.gz (or atetframe227-error-result.tar.gz). Expected collection is 5-20 minutes after relay startup. The finite collector records its UTC deadline in collector-state.json, analyzes an arriving archive once, commits the evidence and ends. No ordinary verdict load or generation starts in this task. No production worktree was needed before measured instruction evidence.

Counts before -> after, named requests: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals belong to the coordinator census. Production changes: zero; B generated: zero; ordinary loads: zero; diagnostic loads: at most one, its execution is recorded by the worker outputs.

Exact next step: {next_step}
Blocker: {'none for measured instruction evidence; compiler follow-up remains' if valid else 'full-run instruction evidence remains pending or requires its recorded outcome inspection'}.
'''
if e:
 text+='\nDiagnostic summary: '+json.dumps({k:e[k] for k in ['full_run_coverage_validated','counted_visits','distinct','instruction_slots','sequence','top_native_groups'] if k in e})+'\n'
 if (R/'vlog.txt').exists():text+='Checker summary: '+(R/'vlog.txt').read_text()
(R/'result.md').write_text(text);(C/'cx/atetframe227/result.md').write_text(text);(dest/'README.md').write_text(text)
for name in ['prepare.py','diagnose.py','worker.py','count_trace.c','count_load.c','server.py','analyze.py','report.py','collector.py','scope.json','synthetic-counts.json','diagnostic-summary.json','instruction-evidence.json','instruction-counts.json.gz','vlog.txt','atetframe224-1.out','atetframe224-1.rc','atetframe224-2.out','atetframe224-2.rc']:
 if (R/name).exists():shutil.copy2(R/name,dest/name)
(dest/'relay-status.json').write_text(json.dumps(relay,indent=2)+'\n')
print(state)
