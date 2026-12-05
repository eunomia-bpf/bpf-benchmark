# Direct arm64 write-tag dispatch

Round35 recovery is committed as 07c89c967bf0e70a4951ed0faa6f860f1957b7ac. Both round35 loads were already durably indexed; recovery performed zero loads. The predecessor worktree had been saved and removed by the reaper.

Restored source commit 999d75d84c applies dd4edf079f8f5fe3dba91739d059ae3f9b015ba6. Candidate f7b3c72d322cf50fb726b5d0d221eae1dbc55adb, Dispatch arm64 writes directly from the base tag, replaces the intermediate write classification with its exact generated predicate. Context writes, ordinary stores, stack bytes and stack metadata keep their routes. Design sentence: a once-verified, faithful ISA interpreter is specialized to the target native code. The round36 delta is one production insertion and three deletions plus one dated freeze-opening record; cumulative production delta is 71 insertions and 45 deletions across three files. The temporary freeze record remains only in the saved candidate.

The extracted before/after write macros passed 1,966,080 comparisons of write route, address, byte value, width and stack tag. The harness covers all 256 tags, ordinary/SP register bases, selected nonstack bases, four ABI modes, five offsets and four widths. git diff --check passed. Scope and size self-review confirmed the change is limited to write dispatch and removes two production lines. Generation completed for post-BGQq50 and post-H1lcV9 only; accepted requests were neither generated nor loaded.

Generating source: f7b3c72d322cf50fb726b5d0d221eae1dbc55adb. Verification-tool commit: 42fcceacadeccb063f960d8a1beeaca6b036c403. Package identity, loader input contexts and guest identity are retained with the comparisons.

- post-BGQq50: executable identity is the same as round35. Its retained refusal remains B9304, processed 16,777,217 instructions, stack 416 B. No load occurred. The mapped native instruction is 0x1f40, strb w14, [x24, x8], with byte 47 and offset maximum 32767.
- post-H1lcV9: executable identity differs from round35. One claim authorized one Spark1 stock-checker load. The refusal was added to the shared index: B10610, processed 16,777,217 instructions, stack 224 B. The debug-line reconstruction maps the next path to native 0x2614, ldr x8, [x13]. Both final indexed lookups return the retained refusals.

These are processing-limit refusals. No source-semantic rejection was established. Earlier verdicts remain associated with their original B and generating source. Retained cohort counts, before -> after:

| Application | Accepted / requests before | Accepted / requests after |
| --- | ---: | ---: |
| arm64 Tracee | 13/31 | 13/31 |
| arm64 Tetragon | 0/2 | 0/2 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| Total | 20/43 | 20/43 |

No acceptance gain occurred. Production was not landed. wt.sh drop saved both candidate commits and the diff at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper36-20261205T052920Z and removed the worktree. The cumulative patch is /workspaces/kprog-raw/copyhelper36/candidate36.patch. All B, inputs, contexts, first-load logs and package archives remain under /workspaces/kprog-raw/copyhelper36; the equivalent post-BGQq50 observation remains under copyhelper35.

Exact next step: restore candidate36.patch in a new task worktree and inspect read-fault, value, tag and payload dispatch at post-H1lcV9 native 0x2614 (x13 is must-nonstack with no arena payload) and the preceding recovered copy paths leading to post-BGQq50 0x1f40. Start from instruction36-native.txt, instruction36-window.txt, instruction36-mapping.json, incoming36.json, ARM64_SIM_L_READ_FAULT_INTO, ARM64_SIM_L_MEM_READ_INTO, ARM64_SIM_L_MEM_READ_TAG_INTO and ARM64_SIM_L_MEM_PAYLOAD_INTO. Direct write-tag dispatch alone provides no gain. Preserve native bytes, pointer identity, stop position, returned count and recovered-fault outcomes. Generate only requests still lacking retained acceptance, compare executable identity and claim/load each changed B once.

Generation, comparison, one first load, collection and indexing completed. No background generation or load remains. The remaining blocker is the two recorded processing-limit outcomes; no infrastructure blocker remains.
