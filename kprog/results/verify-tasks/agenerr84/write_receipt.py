from pathlib import Path
import json,shutil
R=Path('/workspaces/kprog-raw/agenerr84');D=Path('/workspaces/repository/kprog/results/verify-tasks/agenerr84');D.mkdir(parents=True,exist_ok=True)
j=json.loads((R/'jobs.json').read_text())
next_step='Read spark-relay/res/agenerr84-3.out and the fresh Spark driver status first. When /workspaces/kprog-raw/agenerr84/agenerr84-diagnostic-result.tar.gz exists, run python3 /workspaces/kprog-raw/agenerr84/analyze.py once, summarize its histogram.json and analysis-summary.json, and map the hottest ranges plus B23096-B23119 to P. Keep the retained refusal indexed; no ordinary load or new claim for this retained B. Restore f90d6ed796 in a fresh wt.sh task worktree and implement only the lowering change justified by those states; add freeze-open.tsv evidence, check semantics, commit, generate post-xKDiTz only, compare with bsame.py, claim/load only a different B once, and land on a named-request gain. If the diagnostic failed before loading, correct the setup before its first capture; inspect its logs before scheduling anything.'
text=f'''# Tracee copy-loop diagnostic launch

Retained source and verification commit: f90d6ed7965889ef8e78a9b07d759e0ef4dd72e6. Request: arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz. The indexed B remains refused at 16,777,217 processed instructions, 288-byte frame, first refusal B23102. Earlier instruction evidence maps that instruction to the iterator setup for P+0x4290..0x42ac.

Tracee named cohort: 2/3 before and 2/3 after. Requested program: 0/1 before and 0/1 after. This session generated zero programs, made zero claims and performed zero ordinary loads. No production change landed.

One permitted rotating state-log diagnostic is running on spark1 in {j['spark_directory']}. Driver PID {j['spark_driver_pid']}; guest PID {j['spark_guest_pid']}. The first status reported a 926-byte guest log and an empty driver log. Status request agenerr84-3 checks the current sizes and tails. The fresh transfer server is PID {j['workspace_server_pid']}, port {j['workspace_server_port']}. Expected finish estimate: {j['expected_finish_utc']}; completion evidence is the uploaded archive and Spark done file. The archive destination is {j['archive']}. The diagnostic records its own identity and leaves the indexed refusal unchanged.

The diagnostic preserves executable archive member modes, verifies the original input manifest, records kernel and verification executable digests, and keeps the state log compressed. analyze.py is prepared to count instruction visits, summarize the twenty hottest instructions and sixteen hottest 64-instruction ranges, sample varying register states, and map the B23096-B23119 window with agenerr83/source-mapping.json. It has passed a Python syntax check and has not yet processed a capture.

The saved candidate was restored in the task worktree for inspection. No measured state evidence has returned yet. The worktree was saved and removed: {j['saved_worktree']}. The retained candidate commit and its original B stay available. No source changes were committed or landed.

Next step: {next_step}

Blocker: diagnostic output is still running; state-based lowering selection depends on its capture. The session ends with the job recorded, following the no-wait rule.
'''
(R/'README.md').write_text(text)
(R/'next-step.txt').write_text(next_step+'\n')
result=f'''Production commits: none; retained candidate f90d6ed7965889ef8e78a9b07d759e0ef4dd72e6 stays saved and unlanded.
Tracee named cohort 2/3 -> 2/3; requested post-xKDiTz 0/1 -> 0/1.
One permitted diagnostic running on spark1: driver PID {j['spark_driver_pid']}, guest PID {j['spark_guest_pid']}; server PID {j['workspace_server_pid']}, port {j['workspace_server_port']}.
Expected finish estimate {j['expected_finish_utc']}; archive {j['archive']}; Spark logs {j['spark_directory']}/driver.log and guest.log.
Zero generation, zero ordinary loads, zero claims; indexed refusal unchanged (16,777,217 processed, 288-byte frame, first refusal B23102).
Analyzer prepared and syntax-checked; worktree saved and removed at {j['saved_worktree']}.
Exact next step: {next_step}
Blocker: diagnostic capture pending; session ended with job recorded, without waiting.
'''
(R/'result.md').write_text(result)
for dest in [Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/agenerr84/result.md'),Path('/workspaces/.agent-state/kprog-lanes/coordinator/cxc/agenerr84/result.md')]:dest.write_text(result)
for n in ['README.md','result.md','records.json','jobs.json','next-step.txt','diagnose.py','state_log.c','analyze.py','server.py','write_receipt.py','drop.log']:
 shutil.copy2(R/n,D/n)
paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(D.iterdir()) if p.is_file()]
(R/'receipt-paths.txt').write_text('\n'.join(paths)+'\n')
(R/'receipt-message.txt').write_text('Record Tracee copy-loop diagnostic launch and continuation\n')
print('Prepared receipt files',len(paths))
