arange163: typed boundary-state candidate committed; corrected corpus generation and first-load pipeline active.
Unlanded commits:
8ffb9e6be3b7d180a93ee3027b9e3fbafbd3dc39 Use distinct record member names in the region fixture
cf1d165ad0bdd40c28c7b7d5e3e299a444344bf2 Derive boundary field types from original declarations
e2c7874ee225609e0ea6be53f7ff54e1bbdde737 Represent private region values in typed boundary fields
b5ec351ae07cf5643e2489e0d5ee0a76de713b57 Exercise region-private arrays across backward boundaries
ee3ad704b46167b1ce542509b1bf222e9e4cec1e Materialize source-region values at their boundaries
Local final fixture: 4096 executions match, including private anonymous records; BTF, one entry and one stack map retained.
Prior generation: post-3JT6pR RSS 6022304 KiB and post-7d0EC6 RSS 6022992 KiB reached the 6 GiB limit. post-fSeJSO RSS 4626724 KiB and post-pzCbRM RSS 4625776 KiB failed final object emission at the configured 4096-byte backend stack bound. No B was emitted; entry frames and new checker verdicts are unavailable. The recorded B at 2fe955e751 keeps its refusal B80/R10-513 and 3344-byte frame.
Typed optimized region0 copies remain: post-fSeJSO 216/512/88 each direction; post-3JT6pR and post-7d0EC6 216/512/112 each direction. post-pzCbRM is queued. Full metrics in raw typed/region0-storage.json.
Counts before -> snapshot: named Tetragon 0/4 -> 0/4; Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6; supplied arm64 264/349 -> 264/349.
Active PIDs: generation 1091876, pipeline 1091878, collector 1091877 port19964, observer 1092290. Expected outputs approximately 04:25-04:55 UTC, subject to compiler completion. Root /workspaces/kprog-raw/arange163/typed/. No Spark load submitted at snapshot; the pipeline submits relay arange163-1.sh and arange163-2.sh only for new reserved objects. Do not repeat a scheduled claim/load.
Worktree /var/tmp/kprog-worktrees/kprog-arange163 TTL about06:58 UTC; reaper about06:43 UTC. Predecessor arange162 worktree saved/dropped; old collectors996594/1089559 stopped with zero pending jobs.
Exact next step: consume typed/generation.rc and pipeline-state.json, instruction-evidence.json, candidate-comparison.json, load-records.json and *-verdicts.json. Record per request final entry frame, peak RSS, verdict/processed/first-refusal-B via vlog.py. Read-only lookup resolves busy equivalent requests after their owner adds a verdict. On named gain run wt.sh land arange163; otherwise save/drop after generation/packaging, recording the measured instruction cause. Stop collector 1091877 only once every upload/collector is complete. Commit the final receipt with csub/commit.sh. Keep prior indexed verdicts.
Current limitation: final frames, completed peak RSS and checker verdicts depend on active generation; no named acceptance supports landing yet.
