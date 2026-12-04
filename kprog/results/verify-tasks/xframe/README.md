# xframe first candidate

Generation source: `e0c678616dc8a1dcefbd5347e945d01896bc792e` plus `candidate.patch` (one production file, 3 additions and 3 deletions). Verification tool commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. Raw run: `/workspaces/kprog-raw/xframe/candidate1/`. The candidate changes verification-side Clang from O1 to O2. It follows `kprog/docs/design.md`: "simulator 在编译期针对这份数据做特化。"

| Application | Named | Before accepted | Before refused | Before generation errors | Fresh generated | Fresh accepted | Fresh refused | Remaining |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| tetragon | 51 | 0 | 50 | 1 | 0 | 0 | 0 | 51 |
| tracee | 9 | 0 | 9 | 0 | 1 | 0 | 1 | 8 |
| Total | 60 | 0 | 59 | 1 | 1 | 0 | 1 | 59 |

`post-039emL`: before, refused at B1, `invalid write to stack R10 off=-552 size=8`, 2 processed instructions. Fresh O2 B: refused at B2, `invalid write to stack R10 off=-560 size=8`, 3 processed instructions, reported stack depth 496. Generation completed in 140.4 seconds. `programs.tsv` records all named requests and distinguishes the 59 remaining requests from the one newly loaded B.

The first guest attempt stopped during map creation with `KeyError: binary_filter_version`; it reached no verifier load. The completed attempt used `/workspaces/kprog-raw/verify-baseline-20261202/inner/`, the retained application inner-map shapes. Its loader JSON records `refused`; guest exit 0 records completion of the loader harness. `vlog-summary.tsv` was read before the register/instruction excerpt in `refusal-excerpt.txt`.

The O2-only candidate supplies no acceptance gain and is saved rather than landed. Master production code and its application counts remain unchanged by this task. No performance run was performed.

Next: create a new xframe task worktree at master and port the auxiliary-cell liveness reduction from `db3677492b` to the x86 generator. Start from the current `kprog/x86/micro-prog/x86_abi.py` read/write/CFG analysis, `kprog/x86/micro-prog/generate_micro_sim_proofs.py` stack-value enumeration, and `kprog/x86/x86_sim_local_bpf.h` saved-value declarations and tag updates. Preserve unknown-alias coverage and native bytes. Use `/workspaces/kprog-raw/xframe/requests.tsv` for the 60 named requests and `/workspaces/kprog-raw/xframe/before.tsv` plus `before-vlog.tsv` for retained baselines. Generate fresh B after the source change and load each once. Land only with gains and no accepted loss among the named programs.


## Multi-entry auxiliary ARRAY loader boundary (xframe14)

Source inspection revision: `40a2a9f26fa0c5937e1352c1abcd7f71e82f3fa4`.
The requested representation is a B-owned ordinary ARRAY with one entry per
possible CPU. The frozen loader recognizes writable private storage only as
`.bss.kprog_stack`, requires an internal ARRAY with `max_entries == 1`, and
creates it with exactly one entry. An explicit writable `.maps` definition
fails the source relocation section contract before reaching that entry-count
check. The ordinary ARRAY type alone does not supply the requested loader
support. `xframe14-loader-contract.txt` records the exact source predicates.

A standalone ELF map-layout probe opened successfully through libbpf and
reported ARRAY type 2, 4-byte keys, 8-byte values, 256 entries and a non-internal
`.maps` section (`SHT_PROGBITS`, flags 3). The 256 entries are a representative
multi-entry shape, not a measurement of a target's CPU count.
`xframe14-array-shape.txt` records that result and the source-path comparison.
This probe did not load a program or produce a request B.

| Application | Unique named | Before accepted / refused / generation errors | After retained accepted / refused / generation errors |
|---|---:|---|---|
| Tetragon | 51 | 0 / 50 / 1 | 0 / 50 / 1 |
| Tracee | 9 | 0 / 9 / 0 | 0 / 9 / 0 |

All 14 xsleep requests are already members of the 60-request set; they add no
unique requests. The per-request baselines remain in `programs.tsv` and
`/workspaces/kprog-raw/xframe/before.tsv`. The four pilot verifier summaries in
`xframe14-pilot-verifier-summary.tsv` retain their original loads. `post-JnVyYp`
retains its llc generation error above the 4096-byte compiler stack limit.
This session generated zero request B objects, made zero bsame comparisons,
and performed zero request checker loads. There is no new checker verdict.
No generation or load verification revision was exercised in this session.

Production changes: zero. The empty task worktree was saved and dropped at
`/workspaces/kprog-raw/worktrees-saved/kprog-xframe-20261203T192613Z/`.
No background jobs remain.

Next: the coordinator resolves the requested multi-entry private ARRAY
representation against the frozen loader contract. Start with
`kprog/libnativeloader/src/native_loader_trusted.cpp:2738-2782`,
`kprog/verifier_range_shaping.h:19-45`, and
`kprog/x86/micro-prog/generate_micro_sim_proofs.py:1455-1470`.
Typed saved representatives currently occupy verifier-local cells; the
representation must preserve their types and scalar ranges. Once a supported
representation is specified, generate the five named pilots from
`/workspaces/kprog-raw/xframe14/pilots.tsv`, compare changed B with retained B,
and perform each changed B's first stock-checker load. Pilot gains unlock the
60-request cohort. Raw evidence: `/workspaces/kprog-raw/xframe14/`.


## Single-entry per-CPU auxiliary storage (xframe15)

The [progress receipt](xframe15/result.md) records the per-CPU layout, the first
changed-B load, and the continuing pilot generation and load PIDs.


## Completed single-entry auxiliary pilots (xframe16)

The [completed receipt](xframe16/result.md) records four changed B objects,
four first checker loads, and the post-JnVyYp generation error. All four
loads refused stack writes beyond -512; named application counts stay at
Tetragon 0 accepted / 50 refused / 1 generation error and Tracee
0 accepted / 9 refused. The candidate was saved and the worktree removed.


## Compact-frame pilot closeout (xframe20)

The [completed pilot receipt](xframe20/README.md) records five generated B objects, five first checker refusals, the historical post-Gx6qG2 acceptance provenance, and the saved/dropped candidate. The [next step](xframe20/result.md) starts from the preserved source and refusal evidence.

## xframe21 frame pilots

The session checkpoint is in [xframe21/result.md](xframe21/result.md). Four new pilots refuse at the auxiliary frame; post-JnVyYp generation and a queued lifetime candidate remain active. Named retained before/after: Tetragon 14/36/1 accepted/refused/generation-error; Tracee 0/9/0. No production change has landed.
