# Direct arm64 read-tag dispatch

Candidate b0d6fe0b2f73f3bfe77db8b7975438322e38f564, Dispatch arm64 memory reads directly from the base tag, restores candidate36.patch and replaces the intermediate read-source classification with its exact base/tag/width predicates. Native read routes, loaded addresses and values, relocation-offset handling, recovery and metadata paths remain the same. Design sentence: a once-verified, faithful ISA interpreter is specialized to the target native code. Incremental round37 production delta: 4 insertions and 12 deletions. Cumulative production delta: 75 insertions and 57 deletions across three files, plus two dated freeze-opening records. Source is saved, unlanded.

The extracted before/after read macros passed 5,406,720 comparisons of read route, address and value. The harness covers all 256 tags, all 32 base registers, known-nonstack settings -1 through 31, five offsets and four widths. git diff --check passed. Scope and size self-review found the incremental change confined to read dispatch and removing eight production lines. Generation completed for post-BGQq50 and post-H1lcV9 only; no retained accepted request was generated or loaded.

Generating source: b0d6fe0b2f73f3bfe77db8b7975438322e38f564. Verification-tool commit: 42fcceacadeccb063f960d8a1beeaca6b036c403. Both executable identities differ from their most recent retained B, as compared by bsame.py. Both index claims reserved a first load. Each B had exactly one Spark1 stock-checker load; both were durably added to the shared index and final lookups return their retained refusals. Guest status is 0 and package identity, contexts, guest identity and first-load logs are retained. The two vindex verdicts are the acceptance evidence.

- post-BGQq50: B at b0d6fe0b2f73f3bfe77db8b7975438322e38f564 refused at B11211 after 16,777,217 processed instructions, stack 416 B. Debug-line reconstruction maps the next native operation to 0x2514, ldr x14, [x13, #8].
- post-H1lcV9: B at b0d6fe0b2f73f3bfe77db8b7975438322e38f564 refused at B10346 after 16,777,217 processed instructions, stack 224 B. Debug-line reconstruction maps the branch to 0x253c, b.cc 0x2898, following 0x2534 and w13, w8, #0xfff and 0x2538 subs w8, w21, w13. The refusing branch tests a 0..4095 scalar propagated through the page-bound count path.

These are processing-limit refusals. No source-semantic rejection was established. Earlier verdicts keep their original B and generating source. Retained cohort counts, before -> after:

| Application | Accepted / requests before | Accepted / requests after |
| --- | ---: | ---: |
| arm64 Tracee | 13/31 | 13/31 |
| arm64 Tetragon | 0/2 | 0/2 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| Total | 20/43 | 20/43 |

No acceptance gain occurred; production was not landed. The cumulative patch is /workspaces/kprog-raw/copyhelper37/candidate37.patch. B, inputs, contexts, package archives, comparison output, semantic harness and first-load logs remain under /workspaces/kprog-raw/copyhelper37. The task worktree is saved and removed with wt.sh drop; drop37.log names its saved directory.

Exact next step: restore candidate37.patch in a new task worktree, then inspect the page-bound count/value and carry-state flow before native post-H1lcV9 0x2534/0x2538/0x253c and the external read at post-BGQq50 0x2514. Start from instruction37-mapping.json, post-H1lcV9-native-instructions.txt, both native-window and instruction-window files, both checker-tail files, ARM64_SIM_L_READ_FAULT_INTO, ARM64_SIM_L_LOAD_STEP and the arm64 lowering in verifier_shaping.py. Direct read-tag dispatch alone gives no gain. Preserve fault outcome, pointer identity, bytes, stop position and returned count while reducing the represented state. Generate only requests still lacking a retained acceptance, compare executable identity and claim/load each changed B once.

Generation, comparison, two first loads, collection and indexing completed. No background generation or load remains. The remaining blocker is the two recorded processing-limit outcomes; no infrastructure blocker remains.
