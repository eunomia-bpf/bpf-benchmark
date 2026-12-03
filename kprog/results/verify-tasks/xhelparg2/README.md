# Typed RSP-load batch checkpoint

Snapshot 2026-12-03T08:41:21.707461+00:00. The requested production correction already exists on master as f1204c09b0413a27c1fa8d799b6cd8852dec0db9, Preserve typed RSP loads before scalar probe-read lowering, +2/-1 in kprog/x86/x86_sim_inline.h. This session changes production source by zero lines. Its clean detached worktree is /var/tmp/kprog-worktrees/kprog-xhelparg2 at 8057f7356d2db4a8a41edbfcddecb10fa30836e2. The diff from census source d57162001f in x86_sim_inline.h is the RSP exclusion. The running census retains its own source and results.

This session starts the complete assigned 67-request batch: the predecessor's 62 helper-memory refusals plus post-nviD7W, post-VDKo39, post-dvpaJS, post-xJn0TD and post-zTl1tu. The latter five were accepted at 4f5d3f461e and refused at 0dfb182f74, as recorded by xregress. All 67 immediate baseline decisions are refused. baseline-summaries.tsv records the first view of each baseline log through vlog.py.

| Application, assigned requests | Before accepted / loaded | Snapshot generated | Snapshot accepted / loaded |
|---|---:|---:|---:|
| cilium | 0/2 | 2/2 | 0/0 |
| katran | 0/1 | 0/1 | 0/0 |
| otel | 0/4 | 0/4 | 0/0 |
| tetragon | 0/14 | 14/14 | 0/0 |
| tracee | 0/46 | 2/46 | 0/0 |

These are named-cohort counts. Zero newly loaded requests at the snapshot means after acceptance is pending. Application-wide totals belong to the coordinator census. programs.tsv and source-identities.jsonl preserve every request, completed generation identity and native P, metadata, native proof and B digests. The snapshot contains no new generation errors. No timing run was made.

Raw products, logs and scripts remain in /workspaces/kprog-raw/xhelparg2/. Two generation workers run on CPUs 8-19, each with a 1,900,000 KiB virtual-memory ceiling. run.sh waits for generation to finish, records generation.rc, then starts one 3 GiB, two-vCPU guest with six concurrent stock-verifier loads, using the real baseline inner-map shapes. The verification source commit is c6db3ef927932077af2c9cbe7b9507c483d222f9. tools.sha256 records native-link, packet-bounds and verify-b identities. The generator emits each request once into the fresh gen directory; the loader preserves completed per-request decisions.

The batch remains active under outer PID 1639877 and generation PID 1639879. checkpoint.json records the process state. The task worktree remains for these active jobs; its three-hour lifetime starts at creation at 08:26:17Z. Follow result.md before the lifetime ends. This checkpoint ends at the requested short-session boundary. No infrastructure blocker was observed.
