from pathlib import Path
import json,shutil,datetime
R=Path('/workspaces/kprog-raw/aframe237');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');dest=Path('/workspaces/repository/kprog/results/verify-tasks/aframe237');dest.mkdir(parents=True,exist_ok=True)
e=json.loads((R/'final-instruction-evidence.json').read_text()) if (R/'final-instruction-evidence.json').exists() else None
state='address-based diagnostic pending'
if (R/'collection3-timeout').exists():state='collection deadline reached'
if e:state='full-run coverage validated' if e['full_run_coverage_validated'] else 'address-based diagnostic collected; full-run coverage not established'
pids={n:(R/(n+'.pid')).read_text().strip() for n in ['server','collect3'] if (R/(n+'.pid')).exists()}
relay={}
for n in range(1,5):
 q=C/f'spark-relay/res/aframe237-{n}.rc';out=C/f'spark-relay/res/aframe237-{n}.out';relay[str(n)]={'rc':q.read_text().strip() if q.exists() else 'pending','output':out.read_text()[-800:] if out.exists() else ''}
next_step='Read relay aframe237-4 response and /home/yunwei37/kprog-verify/aframe237-setup3/worker.log before dispatching anything. The runner opens guest.log exclusively, so it cannot repeat its diagnostic load. Collect aframe237-setup3-diagnostic-result.tar.gz, run analyze.py, and inspect final-instruction-evidence.json. Restore the aframe235 saved candidate chain in a fresh wt.sh worktree only after selecting the jointly measured sites. Preserve native semantics and the 512-byte combined-frame bound, regenerate only this named request, compare with bsame.py, claim a different B once, and land only a named gain.'
if e and not e['full_run_coverage_validated']:next_step='Read diagnostic-setup3/guest.log and diagnostic-setup3/counters. Correct a setup failure before a diagnostic load; if a diagnostic ran, retain it and its coverage evidence without repeating it. No compiler change is justified by partial counters. Keep the indexed verdict.'
if e and e['full_run_coverage_validated']:next_step='Use final-instruction-evidence.json source_groups and top sites to change the jointly measured contributors in a fresh wt.sh worktree restoring the aframe235 candidate chain. Preserve P and the 512-byte combined frame; regenerate only the named request, bsame compare, claim/load each changed B once and land a named gain.'
summary=f'''Full-run instruction-count diagnostic collection

Named request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.
Retained production candidate: 141536d2258ca6e536d6f09480e259a016813ba7 — Share counted byte-copy cleanup across native exits (unlanded).
Predecessor receipt: 662f7db52e34800d8ea60f3602a124acb95902c0.

Read aframe235 driver results and summarized its indexed refusal with vlog.py: B28937, processed 16777217, stack 464+32 bytes. vindex lookup finds exactly one retained load. No claim, verdict load or generation was repeated. BTF maps B28937 to generated line 56759: ARM64_OP_LOAD of 64 bits, native X8 destination and X8 base, offset zero. This is the instruction at exhaustion, not an aggregate cause.

The first two diagnostic setup attempts stopped before B was loaded. Tracefs reports "The symbol is not unique" for registration on verbose. The second attempt retains the exact error, kallsyms address ffff8000802c4d80 and guest output. Their archives and logs remain under /workspaces/kprog-raw/aframe237/ and /home/yunwei37/kprog-verify/aframe237[-setup2]/. The third runner registers the probe by its captured runtime address, and again requires setup to succeed before loading B. No measurement is inferred from either failed setup.

Prepared one separate diagnostic on the retained B and original map context, 16 GiB guest, with Image/B/verify-b identity assertions. It uses level 1 plus statistics, a 16 MiB rotating buffer, and three tracefs histograms on verbose. Level 1 omits precision-backtracking copies of the instruction prefix. Histograms count normal dispatch plus both pruned-visit formats across the run; table size is 131072. Coverage is reported complete only with all three histograms, zero histogram drops, zero probe misses and 16777216 counted visits; the terminal complexity-limit entry is separate. The stock checker, kernel, native program and retained verdict stay unchanged. The scripts pass local syntax checks and the histogram parser check. Guest registration and count coverage have their own recorded outcomes.

Status: {state}. Relay status: {json.dumps(relay)}.
No production change was selected or landed. The unused aframe237 worktree was saved and dropped at 20:40Z.
Counts before -> after: named Tracee 0/1 -> 0/1; Tracee 139/169 -> 139/169; arm64 263/349 -> 263/349. Application counts are the supplied census totals; no census was run.

Exact next step: {next_step}

Workspace PIDs: {json.dumps(pids)}. Remote PID/log: /home/yunwei37/kprog-verify/aframe237-setup3/worker.pid and worker.log, once relay request 4 executes. Raw output: /workspaces/kprog-raw/aframe237/. Expected archive: aframe237-setup3-diagnostic-result.tar.gz. The finite collector deadline is 20 minutes from its startup. Expected collection is within 5–15 minutes after Spark starts, subject to probe overhead. It analyzes and commits the completed collection and stops only this task's transfer server; it also stops that server at its deadline. Inspect remote worker and guest logs before restoring the server on 10.42.1.20:20237 or dispatching a continuation. Preserve an already-started diagnostic.
Blocker: {'none for collection; compiler follow-up remains' if e and e['full_run_coverage_validated'] else ('diagnostic setup/coverage requires inspection' if e else 'address-based diagnostic execution/collection pending')}.
'''
if e:
 summary+='\nCollected diagnostic: '+json.dumps({k:e[k] for k in ['full_run_coverage_validated','counted_visits','distinct','events','probe_misses','histogram_drops']})+'\n'
 for g in e['source_groups'][:5]:summary+=f"Source group {Path(g['file']).name}:{g['line']}, visits {g['visits']}, sites {g['sites'][:4]}.\n"
(R/'result.md').write_text(summary);(C/'cx/aframe237/result.md').write_text(summary)
for name in ['README.md','result.md']:(dest/name).write_text(summary)
for name in ['report.py','collect3.py','diagnose.py','setup2.py','setup3.py','guest-diagnostic.sh','state_log.c','server.py','analyze.py','check.log','vlog.txt','indexed-verdict.json','instruction-evidence.json','final-instruction-evidence.json','instruction-counts.json.gz']:
 if (R/name).exists():shutil.copy2(R/name,dest/name)
(dest/'relay-status.json').write_text(json.dumps(relay,indent=2)+'\n')
print(state)
