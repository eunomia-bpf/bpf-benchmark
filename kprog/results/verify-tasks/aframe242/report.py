from pathlib import Path
import json,shutil,datetime
R=Path('/workspaces/kprog-raw/aframe242');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');dest=Path('/workspaces/repository/kprog/results/verify-tasks/aframe242');dest.mkdir(parents=True,exist_ok=True)
e=json.loads((R/'instruction-evidence.json').read_text()) if (R/'instruction-evidence.json').exists() else None
relay={}
for n in [1,2]:
 relay[str(n)]={s:(C/f'spark-relay/res/aframe242-{n}.{s}').read_text()[-1600:] if (C/f'spark-relay/res/aframe242-{n}.{s}').exists() else 'pending' for s in ['rc','out']}
pids={n:(R/(n+'.pid')).read_text().strip() for n in ['server','collector'] if (R/(n+'.pid')).exists()}
status='full-run diagnostic dispatched; relay execution/collection pending'
next_step='Read relay aframe242-1 and the remote worker.log before dispatching anything. Collect aframe242-diagnostic-result.tar.gz and run analyze.py once. The worker opens guest.log exclusively and must not be restarted after that file exists. Once complete coverage is established, use the measured source groups together in one candidate; restore the aframe235 candidate chain in a current-master wt.sh task worktree, retain source semantics and the 512-byte combined frame, regenerate only post-HZ4h1r, compare with bsame.py, claim/load each different B once, and land only a named gain.'
if e:
 status='full-run counters collected' if e['full_run_coverage_validated'] else 'diagnostic collected; coverage check did not pass'
 if e['full_run_coverage_validated']:next_step='Use instruction-evidence.json source_groups and top sites to change the measured contributors together in a fresh current-master wt.sh worktree restoring the aframe235 candidate chain. Preserve source semantics and the <=512-byte combined frame, regenerate only post-HZ4h1r, compare with bsame.py, claim/load each different B once and land only a named gain. These are the first complete counters for this candidate.'
 else:next_step='Inspect diagnostic/guest.log, identity.json and counter evidence. Correct only a setup failure before B was loaded; preserve a completed diagnostic and its coverage outcome. Keep the indexed verdict. Select no compiler transformation from incomplete counters.'
if (R/'collector-timeout').exists():status='finite collector deadline reached; inspect remote worker before continuation'
summary=f'''Full-run processing-loop instruction counters for post-HZ4h1r

Named request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.
Retained production candidate: 141536d2258ca6e536d6f09480e259a016813ba7 (unlanded). Its indexed refusal remains at B28937 after 16,777,217 processed instructions, frames 464+32 bytes.

Read aframe240 inspection-summary.json once: the unchanged kernel offers traceon/traceoff/snapshot/stacktrace/enable_event/disable_event, with no histogram trigger. The minimal hist specifications were rejected before B was loaded. All predecessor counters stay zero. Predecessor transfer server 361220 and collector 363200 had exited at inspection.

Reused arange146's completed direct do_check+0xa4 trace-pipe observer on the identical Image digest 0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265. The probe reads the instruction index and successive processing count. The reader covers 262144 indices, above all 36002 B slots including the one .text helper. Its report explicitly includes zero-visit slots. Identity assertions require the retained B and checker binary. A filtered event is enabled only around the diagnostic syscall; the stock kernel, checker, map context and B stay unchanged. This diagnostic records instruction counts and leaves the indexed ordinary refusal unchanged.

Local validation: Python parsing and shell syntax passed; the native reader's synthetic test covered B3 and B36001 with exact totals and sequence bounds. Three transfer inputs returned HTTP 200 at the actual Workspace pod address 10.42.1.20:20242. Guest memory is 16 GiB, outside the generation-only 6 GiB limit. Coverage requires 16777217 visits, sequence 0..16777216, zero gaps, zero trace overruns/dropped events and a mapped index for every visit. A failed setup is retained and uploaded as its own outcome. No compiler candidate has been selected or generated and no production worktree was created.

Status: {status}.
Relay state: {json.dumps(relay)}.
Workspace PIDs: {json.dumps(pids)}. Remote worker PID/log: /home/yunwei37/kprog-verify/aframe242/worker.pid and worker.log. Raw archive: /workspaces/kprog-raw/aframe242/aframe242-diagnostic-result.tar.gz. Started near 2026-12-06T21:10Z; expected collection within 5-15 minutes after relay startup. The finite collector runs for 20 minutes, analyzes and commits the arriving result, and stops only transfer server {pids.get('server','unknown')} after collection or its deadline. Other lines' transfer servers stay as they are.

Counts before -> retained after: named Tracee 0/1 -> 0/1; Tracee 139/169 -> 139/169; arm64 263/349 -> 263/349. Application totals are supplied census values; no new census was run.

Exact next step: {next_step}
Blocker: {'none for measured instruction evidence; compiler follow-up remains' if e and e['full_run_coverage_validated'] else 'full-run diagnostic execution/collection remains pending' if not e else 'diagnostic setup or coverage requires inspection'}.
'''
if e:
 summary+='\nCollected counters: '+json.dumps({k:e[k] for k in ['full_run_coverage_validated','counted_visits','distinct','instruction_slots','zero_visit_slots','sequence']})+'\n'
 for g in e['source_groups'][:8]:summary+=f"Generated line {g['line']}: {g['visits']} visits, leading B sites {g['sites'][:4]}, source {g['text'].strip()}.\n"
 if (R/'vlog.txt').exists():summary+='\nDiagnostic checker summary: '+(R/'vlog.txt').read_text()
(R/'result.md').write_text(summary);(C/'cx/aframe242/result.md').write_text(summary)
(dest/'README.md').write_text(summary);(dest/'result.md').write_text(summary)
for name in ['diagnose.py','count_trace.c','count_load.c','guest-command.sh','server.py','analyze.py','report.py','collector.py','synthetic-counts.json','instruction-evidence.json','instruction-counts.json.gz','vlog.txt']:
 if (R/name).exists():shutil.copy2(R/name,dest/name)
(dest/'relay-status.json').write_text(json.dumps(relay,indent=2)+'\n')
print(status)
