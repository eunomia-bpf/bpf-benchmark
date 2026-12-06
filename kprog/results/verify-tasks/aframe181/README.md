Arm64 materialization scratch reduction, aframe181

The predecessor's simplified-module promotion ended with exit 134 (signal 6), peak RSS 6,186,748 KiB, elapsed 2:29.50. Its last pass is PromotePass on trusted_arm64_arm64_sim_xdp with 4,749,996 entry instructions. The address-space bound is 6,291,456 KiB. aframe179-promotion.time, aframe179-phases.tsv and aframe179-state-measurements.json retain the completed measurement. Its streamed instruction histogram has 707,588 allocations, including 512,097 i64 allocations.

Saved production candidate 726f8c89f6456d8e8d5432684ae8e5ece7943d2d shares the materialization base temporary across mutually exclusive stack/return branches and evaluates the existing unsigned tag-pair expression directly. It follows design.md's compile-time simulator specialization into per-instruction handlers. The production diff has three additions and five deletions in arm64_sim_local_bpf.h and one freeze-open evidence row. The task worktree began at 774ad601e1 and was saved and removed at 11:20:37Z; the saved checkout is /workspaces/kprog-raw/worktrees-saved/kprog-aframe181-20261206T112037Z/. The candidate is not landed.

Focused execution covers all 256 tags, four lazy-base cache states and five boundary values, for 5,120 cases. The baseline and candidate hashes match. The checks cover wraparound, single evaluation of value/tag operands, lazy input-call counts and aliased output. Unoptimized focused IR has 28 versus 24 allocations across two materializations, and 390 versus 374 instructions. unit.json and check-materialize.py retain the checks.

The original retained preprocessor intermediate has 34,130 materialization expansions, 68,260 base declarations and 34,130 tag-pair declarations. The candidate intermediate has 34,130 base declarations and no tag-pair declarations. The scalar-local declaration histogram changes from 721,933 to 653,673, a reduction of 68,260. This is a syntactic declaration count, separate from the post-scalar-replacement instruction histogram. source-locals.json and candidate-source-locals.json record the two inputs and counts.

The production frontend generation of post-5VMIVk at the candidate ended with signal 6; gen.py reports one error, elapsed 77.6 seconds. The timed generation process reports 5,826,088 KiB peak child RSS and exit 1. No B was produced. generation-record.json and generation-detail.log retain this run. The other 19 named requests retain their earlier absence of B; the blocking frontend step was measured on the first named request.

A separate diagnostic preprocess completed in 15.33 seconds at 696,736 KiB; its g0 frontend completed in 57.50 seconds at 5,028,372 KiB. This diagnostic uses compiler intermediates and does not establish a metadata-preserving B frontend. The early-cse/simplifycfg/scalar-replacement/local-simplification diagnostic completed in 48.35 seconds at 2,825,064 KiB. Its streamed histogram records 657,805 allocations and 4,652,812 ordinary entry instructions; PromotePass reports 4,652,813 instructions for the entry. The preceding diagnostic at source 465f9495fad3 had 707,588 allocations and 4,749,996 entry instructions; source and pass ordering differ. candidate-instructions.json records allocation names and opcode counts at candidate 726f8c89f6. Promotion/O2 is running on this input; its final peak and exit are pending. The worker is independent of the removed worktree after preprocessing and frontend completion. measurement-summary.json is the dated snapshot; raw phases.tsv and completed time logs are authoritative. Background PIDs, outputs and estimated completion are in background.json. summarize.py refreshes the snapshot.

The 20 named requests are the retained aframe179 cohort, 13 Tracee and seven OTel. This step generated zero B, made zero comparisons, claims, loads or indexed verdicts, and landed zero changes. Counts retain aframe171's fixed snapshot; indexed acceptance coverage remains 260/326, and the manifest acceptance count remains 260/349.

| Application | Before accepted/manifest | After accepted/manifest |
| --- | ---: | ---: |
| bcc | 23/23 | 23/23 |
| cilium | 27/28 | 27/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 137/169 | 137/169 |
| All | 260/349 | 260/349 |

Exact next step: Run python3 /workspaces/kprog-raw/aframe181/summarize.py after measurement.rc exists. Record the candidate's allocation histogram, entry instruction count, promotion exit, peak and last pass. If promotion completes within the bound, restore the saved candidate in a fresh task worktree and implement the bounded frontend while retaining BTF function/type metadata. Then compare the two prescribed retained refused requests with bsame.py, generate the remaining named requests, claim each changed B and load it once in the 16 GiB guest, record each verdict, and land a named gain. If promotion exceeds the bound, use candidate-instructions.json's named allocation histogram to reduce the measured next source expansion and measure that change. The original production frontend's metadata memory remains an additional unresolved step.

Blockers: production frontend address-space exhaustion; bounded promotion of the reduced diagnostic module is pending; no B yet exists for the 20 named requests.
