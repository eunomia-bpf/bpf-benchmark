# formal107 result

Committed and pushed 73ff8a3f35e026d8c722d8ec8f230cf379f8816b: Select the current exported Arm64 halfword copy branch. Production source delta 0; proof delta +2/-9; the existing 17 declarations in the three task modules remain 17; added admissions 0. Arm64CiliumCallerConfigHalfCopy passes focused Lean checking on current source. It now selects the halfword branch in exported source part 1480. No B generation, checker loads or timing runs.

Prepared two additional one-line source-selection fixes in the shared formal tree: Arm64CiliumCallerLinkSite selects the actual LINK-label part 9504; X86ProducerSubOldCf binds the current byte-read temporary t256. Their focused checks stop at imported object dependencies absent during the inherited package rebuild; they have no successful focused check yet and are uncommitted. Exact patches and source hashes are retained in kprog/formal/results/m5-m6-source-selection-20261205/ and /workspaces/kprog-raw/formal107/. Preserve these own pending edits for the continuation.

Application proof inventory (modules/declarations), before -> after: Cilium 568/4725 -> 568/4725; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1, six witness hashes matching; new complete obligations 0/0/0. M5 package closure remains open.

M6 audit: 662 retired paths absent, 1240/1240 frozen hashes matching, 140 canonical C headers. Additional removals 0; existing cleanup-log.md retirement entries apply.

The inherited formal106 lake build completed with exit 1. Its make check driver remains active: driver PID 564956; make PID 574322; lake PID 574333. It uses CPUs 16-19 and LEAN_NUM_THREADS=2. At 2026-12-05T07:28:16Z, the scan had reached 699/2428; expected completion approximately 07:45-08:00Z. Outputs: /workspaces/kprog-raw/formal106/{full-close.log,full-close.rc,check-close.log,check-close.rc,check-source.txt}. The pending-module focused runs have all ended. No task process is waiting.

Exact next step: read the inherited check-close.rc and terminal errors when available. Check the two pending modules on current dependencies, then commit each as it passes using csub/commit.sh. Start from kprog/formal/KProgFormal/ClightRefinement/Arm64CiliumCallerLinkSite.lean and X86ProducerSubOldCf.lean; their candidate patches are retained alongside this receipt. Continue any newly exposed terminal dependency proof errors, then complete lake build and make check and recount O1/O2/O4. Preserve all unrelated shared-tree edits.

Environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset -c16-19. Formal shared-tree csub/commit.sh exception applies.
