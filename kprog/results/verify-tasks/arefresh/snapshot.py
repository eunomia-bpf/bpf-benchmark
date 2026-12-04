from pathlib import Path
import json,subprocess,collections,datetime,shutil
R=Path('/workspaces/kprog-raw/arefresh');ROOT=Path('/workspaces/repository')
a=json.loads((R/'source-audit.json').read_text());finalizer_pid=int((R/'finalize.pid').read_text());a['workspace_pids']['finalizer']=finalizer_pid;a['expected_finish_utc']='2026-12-04T14:45Z to 15:15Z, estimated from current generation throughput';(R/'source-audit.json').write_text(json.dumps(a,indent=2)+'\n')
subprocess.run(['python3',str(R/'report.py')],check=True,stdin=subprocess.DEVNULL)
state=json.loads((R/'receipt/closeout.json').read_text());rec=json.loads((R/'receipt/records.json').read_text());before=json.loads((R/'before.json').read_text());statuses=dict(collections.Counter(x['status'] for x in rec.values()))
text=f'''# Refresh continuation

Pinned generation source: {(R/'source-commit.txt').read_text().strip()}. Verification source: {(R/'verify-commit.txt').read_text().strip()}.

Snapshot {state['snapshot']}: {len(rec)}/{len(before['selected'])} scoped requests have a recorded generation or checker outcome: {statuses}. programs.tsv and first-refusal-groups.tsv preserve each outcome. Ten accepted requests retained their records with zero generation and zero loads. No production changes.

Background work continues. Generation shell PID 4136323, generation Python PID 4136327, comparison/collection driver PID 4136324, transfer server PID 4136325, finalizer PID {finalizer_pid}. Spark1 worker PID 1371941; Spark2 worker PID 1210157. Expected finish 2026-12-04 14:45-15:15 UTC, estimated from observed generation progress. The worktree /var/tmp/kprog-worktrees/kprog-arefresh is still required by generation. Its original creation was around 13:16 UTC; wt.sh enforces its 3-hour lifetime.

Exact next step: inspect /workspaces/kprog-raw/arefresh/driver.log, generate.log, records.json and jobs.json. Leave the existing generation and loading processes running. The finalizer /workspaces/kprog-raw/arefresh/finalize.py waits for driver.done, runs report.py, drops arefresh through wt.sh, copies the final receipt, commits/pushes it through csub/commit.sh, and writes finalize.done with the resulting commit. The committed snapshot precedes the finalizer so progress is reviewable while work continues. The active worktree is retained until generation ends.

If finalize.done is present, read it and the updated README.md, programs.tsv, counts.tsv and result.md. If a process exits early, inspect its existing log and claims; resume the existing queue without regenerating completed requests or reloading retained B. All scripts and raw data are under /workspaces/kprog-raw/arefresh/.

Known blocker: llc-18 exits 1 while parsing ordered MIR with a duplicate local value definition. Start a follow-up compiler task from kprog/verifier_shaping.py frame_allocation, the affected gen/<request>/generation.log and gen.json files, and the saved generation logs in evidence.tar.gz. The current refresh keeps its fixed source and records generation errors separately from checker refusals.
'''
(R/'receipt/result.md').write_text(text)
D=ROOT/'kprog/results/verify-tasks/arefresh';D.mkdir(parents=True,exist_ok=True)
for p in (R/'receipt').iterdir():shutil.copyfile(p,D/p.name)
print('snapshot files',len(list(D.iterdir())),'states',statuses,'evidence bytes',(D/'evidence.tar.gz').stat().st_size)
