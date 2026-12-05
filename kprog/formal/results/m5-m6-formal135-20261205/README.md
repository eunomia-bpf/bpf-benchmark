# Exported-source closure recovery

Checks: predecessor-closure=1, backedge-limited=1, inspect=0.

Application inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.

O1/O2/O4 retained scoped witnesses: {'O1': 4, 'O2': 1, 'O4': 1} -> {'O1': 4, 'O2': 1, 'O4': 1}.

M6: 662 retired paths; present 0; 1240 frozen files; changed 0; 140 canonical headers. Additional removals 0; cleanup-log.md:393 prior entries apply.

Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.

Next step / blocker: The 200000-heartbeat check hit its deterministic limit at whnf in both numeric lemmas; the pending check uses 2000000 heartbeats. First read /workspaces/kprog-raw/formal135/backedge.rc and backedge.log. The new Arm64MemsetTagTransferBackedge.lean is an uncommitted candidate (snapshot backedge-candidate.lean and pending-backedge.patch). Its first/last lemmas follow the exported 9-step initial tail and 7-step final tail. If the target passes, commit this module with csub/commit.sh; otherwise fix its first goal before committing. M5 remains open: Arm64MemsetTagTransferLoop.lean still assumes the old per-byte transfer loop. The exported source work is address; ((selector; storeGuard); tail), and tail sets step = 8 - (at & 7), breaks when len - i <= step, then advances by step. Integrate the new Arm64MemsetTagTransferBackedge source decomposition and first/last run lemmas into Arm64MemsetTagTransferLoop.lean; update setup continuations and replace the unconditional i+1 advance/inactive composition. Adapt Arm64MemsetTagTransferComplete.lean to the two aligned transfers at i=0 and i=8, with final counter still 8. Check Arm64MemsetTagTransferStore.lean and Complete directly, then run the predecessor closure target list. Start full.sh only after closure passes. Full lake build and make check have not started. Preserve /workspaces/kprog-raw/formal129/flagmemory-pending.patch. M6 already has all 662 retired paths absent and 1240 frozen files unchanged; cleanup-log.md:393 prior entries apply.

Background jobs: {"backedge": {"pid": 107405, "state": "Ss", "output": "/workspaces/kprog-raw/formal135/backedge.log", "expected_finish_utc_estimate": "2026-12-05T19:02:20.016931+00:00"}}

Receipt: kprog/formal/results/m5-m6-formal135-20261205/.
