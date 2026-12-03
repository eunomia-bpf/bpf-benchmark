# Stack representation admission checkpoint

Inspection master: `6442b0e3f35ce5088cb7438cdcb347ebffa93f49`. Production changes: 0 lines. New B generations: 0. New stock-verifier loads: 0.

| Application | Candidate requests | Retained accepted before | Accepted after inspection | New loads |
|---|---:|---:|---:|---:|
| Tracee | 2 | 0 | 0 | 0 |

OTel, Tetragon, BCC, Cilium and Katran have zero selected candidate requests in this checkpoint. Full application counts remain with the coordinator census.

## Candidate list

| Request | Typed source and native save | Reload / first native access | Retained first refusal | Independent recorded P read |
|---|---|---|---|---|
| post-9DzzgJ | map lookup result at P0x28, saved at P0x1e0 to stack+120 | P0xbd8 / P0xbdd | scalar address, B27202, processed 8698 | P0x765f |
| post-AbkoOn | map lookup result at P0x28, saved at P0x1e5 to stack+128 | P0xc6f / P0xc77 | scalar address, B22529, processed 8729 | P0x7751 |

The pointer-save provenance is established: result at 0x28, register copy at 0x36, copy at 0xaf or 0xb4, then the listed save. The retained first-refusal source correspondence reaches the later stack reload. B26841/26842 and B22181/22182 are load instructions mapped to those reloads; the exact metadata transition remains to be traced.

These two candidates prevent closing the admission search as empty. Their previously recorded independent P reads occur later in native instruction order. This checkpoint has not proved the absence of every other earlier P-side read, path dominance, or the exact saved-cell invalidation. It records candidates for that audit and introduces no production change.

## Retained-record search

The master baseline's scalar-access group has 162 requests; xscalar classifies 158 as P-side, one division case as resolved, two as already accepted, and one as a typed-context-load issue. The saved-pointer issue in post-fBBMk9 retains its separate P read at 0x2c8 before the reload at 0x50ae.

Later master task tables expose additional scalar refusals. The xumin/xumin5 records contain 44. All 44 now have first-refusal-to-P source correspondence: 26 use retained captured mappings and 18 use text rendered from retained proof objects. The generator render files match between their generation commit c44616c3546439a569a4f9fc50bf92744dd3d2c9 and the task worktree. A captured-source control has identical lines except two include paths; source line counts and every remaining line match. No B object was regenerated or reloaded.

Of these 44, four first-refusal native PCs precede their previously documented independent P read. post-MbcWYu's stack+168 is initialized to zero at P0x14 and receives ordinary bytes from a user-memory read at P0x6cf, then reloads at P0x6d4 before P0x6e9. It supplies no preserved typed-pointer value for this task. post-GvKABZ's immediate first-access register slice does not identify a stack reload, so it is not admitted on that evidence. The other two form the candidate list above. The remaining 40 have an independent documented P read at or before their mapped refusal in native instruction order; this comparison does not relabel their actual first refusals.

The search also reads the xargtype, xptrdiff, xmeta and xgolabels records at the inspection master. Those retain their per-request diagnoses. In particular, xmeta's post-iXPAA7 has a separate P read at 0xb8; post-GGEWu5 is a helper-destination refusal rather than this scalar-memory-access class.

Candidate B generation: c44616c3546439a569a4f9fc50bf92744dd3d2c9. Candidate loads used verification tool 7af777daa2130dff6b77289e410a0e3e1cdbb473, verify_guest.py SHA-256 8c78220f6301f928e987fa7fde24854c12131b6a581461e3222a03eb0d65cd56. Per-artifact hashes and source identities are in diagnosis.json and inspection-evidence.tar.gz.

## Exact next step

Create a fresh task worktree. Start from /workspaces/kprog-raw/xstackrep/xstackrep3/candidate-correspondence.json, post-9DzzgJ-stack-provenance.json, post-AbkoOn-stack-provenance.json, additional-first-refusals.json and candidates.tsv. Audit earlier P reads for the two candidates, then trace stack+120 and stack+128 through the saved-value/tag operations in kprog/x86/x86_sim_local_bpf.h, beginning at the save PCs and the B reload mappings above. Determine the first executed metadata erasure. A faithful B change is checked with newly generated B and one stock-verifier load per named program. Production landing still requires an acceptance gain with no accepted request lost in the named set.

Raw output: /workspaces/kprog-raw/xstackrep/xstackrep3/. This short session ends after the new admission diagnosis. The B-side fix and final admission audit remain open. No external blocker was encountered.
