Arm64 Tetragon post-JJoagQ selector frame preservation, 2026-12-06

Measured cause and implementation are complete. Candidate production source is 1804726a68; verification source is c65d03ba6587a59916d4e33853e8757c12664b10. No production change has landed yet. The request keeps its retained b9e5a73978 refusal (B1247 / P0x138, 6,043 processed instructions, 440-byte frame) while candidate generation and its single-load pipeline run.

The selector corresponding to the first native save component is source storage 401, reaching-definition component 455829. The second is source slot 371 split to storage 419, component 455784. Both carry context_tag=True and width=8, with STD/LDD accesses; both are ineligible for the existing narrow-access promotion pass because their accesses already have full width. The former packing call protected only promoted storage. Its subsequent narrowing could therefore reduce these existing full-width dependencies to adjacent low words. Native P0x1404 saves x20/x19; the retained capture records selector values 8 and 12 at B31562/B31609, with the corresponding imprecise restores at P0x14b0. The retained capture and verdict stay attached to b9e5a73978.

The corrected packing call protects every context-tag storage identity, including existing full-width cells. A separate eligibility correction also handles eight-byte declarations whose remaining accesses are entirely low-word operations, zero extending their private stores. Native low-word values and native memory effects are preserved. Mixed accesses with observed upper halves remain unchanged. The compiler changes follow kprog/docs/design.md's faithful ISA interpreter requirement and add no runtime checks.

A compiler layout diagnostic from the retained pre-packing MIR measures a 472-byte frame. The two selectors retain distinct eight-byte cells: source storage 401 packs to storage 396 at fp-352, and storage 419 stays at fp-416. Evidence is in selector-component-mapping.json, selector-packing-evidence.json and guarded-layout.json. The diagnostic emits frame MIR rather than another executable B. All 45 focused tests pass; eligibility-regression.log records a failing pre-correction unit case and its passing correction. Intermediate-only mapping and eligibility generations were stopped after their products supplied the analysis, before any load; their stop records and logs stay in the raw directory.

Commits in the task worktree:
1804726a68 Retain existing full-width tag components through arm64 frame packing
899f054540 Check observed upper halves remain unchanged during selector promotion
a5c985a8e4 Preserve full-width selector accesses in existing arm64 frame cells
0bc8e28106 Retain arm64 tag dependency chain alongside current loop lowering

Named landed-source application counts: Tetragon post-JJoagQ 0/1 -> 0/1 (candidate pending); BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full application totals remain with the coordinator census. The other fourteen requests have not been generated or loaded.

Background jobs, started at approximately 07:02 UTC:
- Final gen.py driver PID 654473, output /workspaces/kprog-raw/atetframe126/candidate-gen/, log final-generation-driver.log, completion final-generate.rc. Its generation subprocess alone has the 6 GiB limit.
- Compare/claim/load/index pipeline PID 654475, log final-pipeline.log, status pipeline-state.json, completion pipeline.done. It compares against the retained atetframe119 B with bsame.py; same retains the verdict, claim 0 retained and 3 busy skip loads, claim 1 reserved allows one 16 GiB Spark guest load. Guest loads run outside the generation memory limit. Relay request will be spark-relay/req/atetframe126-1.sh. Result archive will be /workspaces/kprog-raw/atetframe126/atetframe126-001-result.tar.gz; indexed verdicts will be load-results.json.
- Compiler intermediate retention PID 654474, log retain-final-mir.log, products /var/tmp/kprog-tmp/atetframe126/retained-selector/.
Expected generation and load completion is approximately 07:10–07:15 UTC; actual timing is recorded in the output. No external blocker is recorded.

Exact next step: read pipeline-state.json and final-generate.rc, then pipeline.done/load-results.json. Summarize any checker log with coordinator/tools/vlog.py. If the named request is accepted, land using wt.sh land atetframe126 and generate the other fourteen still-refused requests from landed source with retained-B comparisons and claims. If refused or retained-refused, record its first instruction and processed count, then save/drop using wt.sh drop atetframe126 and continue from that measured instruction. If the pipeline reports an error, correct that step without loading an indexed B again. Refresh this receipt with the final verdict and landing/drop result. The live worktree was created around 06:49 UTC and must be landed or saved/dropped by 09:49 UTC; the recorded commits remain in the shared object store.
