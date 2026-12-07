from pathlib import Path
import datetime,json,shutil,subprocess,hashlib,gzip
R=Path('/workspaces/kprog-raw/agenerr139')
D=Path('/workspaces/repository/kprog/results/verify-tasks/agenerr139');D.mkdir(parents=True,exist_ok=True)
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/agenerr139')
request='arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz'
record=json.loads(Path('/workspaces/kprog-raw/agenerr138/records.json').read_text())[request]
for name in ['count_trace.c','count_load.c','diagnose.py','analyze.py','loop_analysis.py','collector.py','report.py']:
 if (R/name).exists():shutil.copyfile(R/name,D/name)
for name in ['instruction-evidence.json','loop-evidence.json','vlog.txt','collection.error','collection.done','collection.timeout']:
 if (R/name).exists():shutil.copyfile(R/name,D/name)
for name in ['identity.json','event-format.txt','trace-stats.txt']:
 if (R/'diagnostic'/name).exists():shutil.copyfile(R/'diagnostic'/name,D/name)
if (R/'diagnostic/counters.json').exists():
 with (R/'diagnostic/counters.json').open('rb') as source,gzip.open(D/'counters.json.gz','wb') as target:shutil.copyfileobj(source,target)
pids={name:(R/(name+'.pid')).read_text().strip() for name in ['server','collector'] if (R/(name+'.pid')).exists()}
blockers='current live interval evidence depends on the queued Spark diagnostic'
status='Diagnostic queued through spark1 relay agenerr139-1; archive pending.'
next_step='Read /workspaces/kprog-raw/agenerr139/collection.done, collection.error or collection.timeout and the Spark relay response. On complete coverage, read instruction-evidence.json and loop-evidence.json; select the next faithful lowering for the measured leading loop live interval. Restore candidate 8b30b64c18d4754e0f2ff8287c00473418bc64e9 in a fresh task worktree before production edits. Generate only post-xKDiTz, compare with bsame.py and load a changed reserved B once.'
if (R/'loop-evidence.json').exists():
 evidence=json.loads((R/'loop-evidence.json').read_text())
 blockers='none; measured instruction evidence is ready for the compiler continuation'
 status='Diagnostic collected and source-bound natural-loop evidence recorded.\n'
 for row in evidence['loops'][:3]:status+=f"Loop B{row['head']} / P-region {row.get('P_region')}: {row['exclusive_visits']} exclusive visits; {row.get('incoming_states',0)} observed incoming states.\n"
 next_step='Read instruction-evidence.json and loop-evidence.json and select the next faithful lowering for the leading loop live interval. Restore candidate 8b30b64c18d4754e0f2ff8287c00473418bc64e9 in a fresh task worktree. Generate only post-xKDiTz, compare with bsame.py and load a changed reserved B once.'
text=f'''Tracee post-xKDiTz current-bytecode diagnostic

Read agenerr138 pipeline.done and records.json once. B at {record['source_commit']} was refused at B32092 / P0x2ee0 after 16,777,217 processed instructions, frame 392 B. The previous comparison was different. Read-only verdict lookup retained the agenerr138 refusal. This task performed zero generation, zero claims and zero ordinary loads.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Application totals remain the coordinator census's responsibility.

The retained ordinary log contains 2,907 instruction records and supplies no whole-run region ranking. One separate diagnostic invocation uses the retained B, checker and existing image with a 16 GiB guest, aframe242-derived direct processing-loop observer, and a rotating state log. Counter totals must cover sequence 0..16,777,216 without gaps or trace overruns before whole-run attribution. Observed state differences are recorded with their capture scope. The indexed verdict remains unchanged.

Diagnostic source and verification source: {record['source_commit']}.
B SHA256: {record['B_sha256']}.
Checker SHA256: {record['verify_b_sha256']}.
Image SHA256: 0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265.

{status}

Raw output: {R}; expected archive agenerr139-diagnostic-result.tar.gz. Remote directory /home/yunwei37/kprog-verify/agenerr139; worker.pid, guest.pid and worker.log record remote progress. Workspace address 10.42.1.20. Local PIDs: {json.dumps(pids)}. Finite collector deadline: {(R/'deadline.txt').read_text().strip() if (R/'deadline.txt').exists() else 'not yet started'}; guest bound 600 seconds after boot. Relay pickup is pending when its response file is absent. The collector analyzes an arriving archive, commits the diagnostic receipt, and stops this task's transfer server. Its timeout retains the queued request and exact next step.

Local checks: both diagnostic C inputs pass gcc -fsyntax-only; Python diagnostic and analysis sources compile. This task created no production candidate. Its empty task worktree was dropped.

NEXT: {next_step}
Blockers: {blockers}.
Recorded {datetime.datetime.now(datetime.timezone.utc).isoformat()}.
'''
(D/'README.md').write_text(text);(R/'result.md').write_text(text);(C/'result.md').write_text(text)
(D/'counts.tsv').write_text('application\tbefore_accepted\tafter_accepted\tnamed_total\nTracee\t2\t2\t3\npost-xKDiTz\t0\t0\t1\n')
(D/'retained-verdict.json').write_text(json.dumps({k:record[k] for k in ['request','app','source_commit','verify_commit','B','context','B_sha256','verify_b_sha256','status','log','comparison']},indent=2)+'\n')
