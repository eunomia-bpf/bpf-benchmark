# OTel probe-read length verification

Generated B uses base e9d0bfd40b5b840144b41f04541f06d8fba139a6 with the 11-line patch in `probe-read-length.patch`.
The patched `kprog/x86/packet_bounds_ir.cpp` SHA-256 is af1787d54332cfcc26f792c25e7852b19a3d51d7c1fec765ba5d765ac0cdb65b.
Verification tool: 90eb95b995f2dd20e4f33995d7b83b62bc32ca9f. Run directory: `/workspaces/kprog-raw/xgolabels/`.

The change zero-extends the original u32 probe-read length into its 64-bit BPF argument register.
The kernel helper prototype declares its size argument as u32 (`kernel/trace/bpf_trace.c:183`).
This implements the design's validation step: the service specializes the faithful interpreter to P, compiles B, and submits B to the stock verifier (`kprog/docs/design.md:134`).

| Application | Retained accepted | Candidate accepted | Programs |
|---|---:|---:|---:|
| OTel | 5 | 6 | 14 |

`perf_go_labels` changes from refused to accepted. Its retained refusal is `R2 min value is negative` at B instruction 2926, `call bpf_probe_read_user#112`.
The candidate is accepted after processing 165763 instructions, with stack depth 208.
Gained programs: perf_go_labels. Lost accepted programs: none.
`programs.tsv` contains every OTel program's before/after verdict; `verdicts.tsv` retains the current refusal diagnostics.

The candidate was generated in the task worktree. The affected B was loaded once, followed by one new load of each remaining generated OTel B, with one 3 GiB guest and one load worker.
The retained comparison is `kprog/results/verify-fix-20261202/vfscalar21/programs.tsv` (generator e38ac0620c).
`raw-records.tar.gz` preserves generation records, verifier logs, compiler/source identities, the helper ABI excerpt and the candidate patch.

Landing is pending: the required `/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh` changes into `/workspaces/repository` and updates `refs/heads/master`; it has no detached-worktree commit mode.
The prepared production patch is preserved for a worktree-aware commit and landing.

The task worktree was saved and removed with `wt.sh drop xgolabels`. The verified production patch remains at `/workspaces/kprog-raw/xgolabels/verified-production.patch`; this receipt commit records the candidate results.
