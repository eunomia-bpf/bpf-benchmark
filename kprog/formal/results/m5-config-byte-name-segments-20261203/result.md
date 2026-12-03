# Name-segment proof completed

Proof commit: 622149c492cfa7d5ebe295a583a772e90d1e72f1.
Arm64CiliumCallerConfigBytePrefix compiles (39.76 s, peak PSS 5297321 KiB, existing 8 GiB guard). The 795 names are split into 13 kernel-checked segments. Production +0/-0; proof +21/-1.
The three focused public theorem queries and 1317 retained public axiom queries pass without sorryAx or Lean.ofReduceBool.
Cilium inventory: 568/4647 -> 568/4661 modules/declarations. BCC, Katran, OTel, Tetragon, Tracee: 0/0 -> 0/0 each.
The full scan remains pending; retained predecessor scan: 2166 modules, 2 failed and 353 blocked. This session resolves its ConfigBytePrefix failure only; no new library-wide count is claimed.

Exact next step: migrate kprog/formal/KProgFormal/ClightRefinement/X86CallFrameClear.lean to the shared-tagword contract. Start with /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal16/pending-shared-tagword.patch and pending-shared-tagword.json (41 retained drafts). Then run the full dependency scan, starting from formal16/library-readonly.py, topo-guarded-initial.py and direct-cache.json, using the existing guard and task CPU allocation. Pointer-valued unsigned-long ADD remains at its imported boundary.

Receipt: kprog/formal/results/m5-config-byte-name-segments-20261203/receipt.json and logs/. No active task-owned compilation remains. Zero stock-verifier loads and timing runs.
