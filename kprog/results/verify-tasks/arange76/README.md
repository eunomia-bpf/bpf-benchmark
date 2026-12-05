# Slot 42 independent tag storage

Candidate d0692fb24c adds one complete 8-byte tag word for arm64 stack slot 42 alongside slot 38. Other slots retain their packed four-bit tags. The declaration size covers both complete words, and the existing scalar invalidation visits all words. This follows the registers-and-stack paragraph of kprog/docs/design.md: handlers read source register slots, perform ordinary eBPF arithmetic with type tracking, and write the target register values back.

The six arange75 candidate patches were restored through the coordinator-managed arange76 worktree. The new candidate changes only kprog/verifier_range_shaping.h and its evidence row in kprog/docs/freeze-open.tsv. Production candidate identities, newest first:

```
d0692fb24cca411aa3175d57e30f6dffc46167c6 Isolate arm64 slot 42 tag updates in a complete word
7f2cc6e1f9a249c109ac59fe2954d3c104f86b90 Remove covered copy-tail entries across loop fallback boundaries
629dbd2f2abc24e5a3b4b12ff439716e10124345 Carry one local count through the earlier arm64 copy tail
0f621126017ab90e7053201248d5ecc3cb9e70c4 Carry one remaining count through the arm64 copy tail
084dfed7ca20b278c0814269732089ba0cecd35d Pack arm64 stack tags while isolating copy destination
b212663fb82e77de58b7fa6292c65a1bb948c331 Keep arm64 copy loop metadata in one helper frame
4719002a71cdd8ad1445b3bf7f304c6ee1adf1e2 Isolate arm64 copy destination tag state
```

The extracted production macros passed 4,196,352 tag comparisons covering all 128 slots, all 16 tag values, packed-neighbor independence, separate words for slots 38 and 42, storage bounds, and SAVED_SCALAR/SAVED_SCALAR32 invalidation. check_tags.py is the retained recipe and tag-equivalence.json is its result. Architectural bytes, representatives, registers, flags, and fault dispatch code have zero edits in the new candidate.

Counts at receipt: Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6; representatives 0/2 -> 0/2. No new guest verdict or production landing is recorded. The nineteen other cohort requests have zero regeneration or reload. Existing indexed verdicts remain with their B.

Generation of post-3JT6pR and post-7d0EC6 is running at candidate d0692fb24c. Pipeline PID 282623; completion/submission/cleanup PID 284369. Each generation process inherits a 6 GiB virtual-memory limit and CPUs 8-19; the two workers are within the task share. Guest load workers run outside that limit with 16 GiB guests. Expected generation completion is approximately 2026-12-05T21:53Z, based on the preceding roughly 380-second generations. Raw outputs are /workspaces/kprog-raw/arange76/, with compiler intermediates in /var/tmp/kprog-tmp/arange76/.

The completion job writes pipeline.done and after-generation.json, compares executable B identity against each request's most recent indexed B through bsame.py, computes the rounded combined frame size, and skips loads on same B, retained index verdicts, frames above 512 bytes, or a busy claim. A reserved claim alone permits a first load. Eligible jobs are packaged with identity manifests and submitted as spark-relay/req/arange76-1.sh and arange76-2.sh through HTTP port 19476. Verification source is c65d03ba6587a59916d4e33853e8757c12664b10; verify_guest.py and verify-b hashes are in each input manifest. The completion job saves and drops the task worktree after packaging, recording its path in worktree-drop.log.

Exact next step: read after-generation.json, candidate-comparison.json, and submission.log. When arange76-001-result.tar.gz and arange76-002-result.tar.gz exist, run collect.py once per submitted phase; it checks archive/input/checker identities and indexes each verdict under the original claim. Summarize each checker log with coordinator/tools/vlog.py, recording only the verdict, processed count, and first refusal instruction in the receipt. On a representative gain, restore the seven saved commits in a fresh coordinator-managed task worktree, land with wt.sh land, then generate the nineteen others that lack a retained acceptance. On no gain, retain the first-refusal instruction evidence and select the next lowering change from that measured instruction. If generation or frame checking prevents a load, record that exact result before continuing. Do not run another load for an existing retained verdict.

The active session ends with detached generation and completion jobs. Their PIDs, outputs, and next collection step are recorded above. No independent source change can be selected until this candidate's generation and first-verdict outputs exist.
