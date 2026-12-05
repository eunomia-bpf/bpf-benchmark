# Bounded native zero-fill lowering

Production commit: `621e8be26b80ff989aacfcbd31f0cbf22eea3791`.
Validation-scope commit: `1226d898419a38419198ef517033feaf87844136`.
Generation used `3f7beaaf03d56c85ab8077b0a7f3726ee24dfaba`, rebased and landed by `wt.sh land copyhelper`; `landing.json` records both identities. Loads used kprog/verify commit `508fd438b146880fc4b7de0b44b8087745cb7257`.

The generator lowers proven zero-valued native memset calls into reads from zeroed read-only storage. x86 retains its existing native count proof and map-destination selection. arm64 selects the helper representation only when the compiler proves a map destination, zero byte and a length at most 4096; other calls keep their native loop representation. Destination extent remains checked by the stock checker. Native return values, memory-tag effects and register clobbers are retained.

Design: `kprog/docs/design.md`, validation step 2, specializes the faithful interpreter I to P, compiles B and submits B to the stock verifier. The change adds 32 production lines and removes 4; the validation-scope record adds one line. The kernel, native input P and performance setup remain at their recorded versions.

| Target application | Requests | Accepted before | Accepted after | Refused after |
| --- | ---: | ---: | ---: | ---: |
| x86 Tracee | 8 | 0 | 1 | 7 |
| x86 Tetragon | 2 | 0 | 0 | 2 |
| arm64 Tracee | 23 | 0 | 0 | 23 |

The separate accepted arm64 Tracee control `post-MK9IhI` remains accepted (1/1 before and after), with 4,786,880 processed instructions and a 184-byte frame. The x86 gain is `post-ByqAD8`: accepted after 4,188,008 processed instructions with a 440-byte frame. These counts cover this task's requests; application-wide counts belong to the master's census.

All 34 requests generated B. The 18 analysis-limit requests in aptr8 are covered. Executable-section comparisons against retained B are recorded in the phase identity files. Every changed executable first passed the shared verdict-index lookup; index hits retained their verdicts. There were 33 actual loads: 24 arm64 and 9 x86. `post-vGBOlO` reused the equivalent B and matching loader context of `post-fg2gAp`; both records identify that retained load. Each actual load was added to the shared index.

The semantic check exercised 16,392 zero-fill and retained-fill cases: bytes, untouched suffix, zero length, helper selection, memory-tag transfer and clobbers. x86 zero and nonzero selection cases are retained. Two copy counterexamples record the distinct first-zero exit and per-byte recovered-fault behavior. Their bulk-copy replacement changes bytes, so those copies retain their original operations.

The remaining target verdicts are 7 auxiliary-frame refusals, 2 private-stack source-read range refusals, 2 map-offset range refusals and 21 analysis-limit refusals. `programs.tsv` gives every verdict, B index, processed count, object, log and reuse mode. `instruction-reasons.tsv` maps each refusal to the instruction evidence; `checker-evidence.tar.gz` contains the register/branch windows, source-line mappings, loader receipts, contexts and compressed checker logs. The phase identity files record load inputs and hashes, and `native-input-identities.json` records the unchanged native inputs.

Start the follow-up from `result.md` and the current master. Raw inputs and generated B remain under `/workspaces/kprog-raw/copyhelper/`.

## Copy and fill continuation (2026-12-04, round4)

The 27 distinct remaining targets and the accepted control were regenerated. [Round 4](round4/README.md) records the per-application counts, first verdicts, helper semantic checks and candidate disposition. Continue from [round4/result.md](round4/result.md).

## Native copy continuation (2026-12-04, round6)

[Round 6](round6/README.md) records all 40 named request verdicts, the four landed copy-representation commits and their exact source associations. Accepted counts by latest-artifact baseline are arm64 Tracee 2 to 2 of 28, arm64 Tetragon 0 to 0 of 2, x86 Tracee 1 to 2 of 8, and x86 Tetragon 0 to 0 of 2. Continue from [round6/result.md](round6/result.md).

[Round 16](round16/result.md) records the landed copy exit-register materialization and post-LfbSoQ acceptance. Named-cohort counts advanced from 12/40 to 13/40: x86 Tracee 6/8 to 7/8, x86 Tetragon 0/2 to 0/2, arm64 Tracee 6/28 to 6/28 and arm64 Tetragon 0/2 to 0/2. Its result lists the continuing generation and first-load jobs.

[Round 20](round20/result.md) records the landed frontend CFG simplification and three new arm64 Tracee acceptances. The original cohort advanced from 16/40 to 19/40; the extended cohort advanced from 16/43 to 19/43. All 24 remaining requests have indexed verdicts from 22 first loads and two equivalent retained results.

[Round 24](round24/result.md) records the inherited native-bound candidate and completed-count candidate, two first loads at the new source commit, the unchanged 20/43 cohort count, and the source locations for the remaining processing limits. Both candidate commits are saved for continuation.

[Round 25](round25/result.md) records the completed-position count candidate, 25431 semantic comparisons, two indexed first loads, native instruction mappings and the unchanged 20/43 cohort. The unlanded candidate is saved for continuation.

[Round 26](round26/result.md) records the independent arm64 byte-copy cursor range candidate, 25431 semantic comparisons, two indexed first loads, the unchanged 20/43 cohort and native pointer-read mappings at 0x2618 and 0x2650. The unlanded four-line candidate is saved for continuation.

[Round 28](round28/result.md) records full-width and recovered-fault destination convergence, 42240 semantic comparisons, two retained equivalent-bytecode refusals, two new indexed first loads, and the unchanged 20/43 cohort. Three candidate commits were saved unlanded with instruction evidence for native 0x2534 and 0x1fa8.

[Round 29](round29/result.md) records packed copy-result range propagation, 42240 load-routing semantic comparisons, two changed B with indexed first-load processing-limit refusals, the unchanged 20/43 cohort, and native instruction mappings at 0x2198 and 0x27e4. The committed candidate is saved unlanded.

[Round 30](round30/result.md) records map-value nullability propagation, 42240 load-routing and 62208 fault-routing comparisons, two indexed first-load processing-limit refusals, unchanged 20/43 cohort counts, and source non-stack address facts. The candidate is saved unlanded.

[Round 31](round31/result.md) records must-nonstack access dispatch, 69264 dispatch and 42240 load-routing comparisons, two changed B with indexed first-load processing-limit refusals, unchanged 20/43 cohort counts, and source mappings at 0x2550 and 0x2700. The candidate commits are saved unlanded.

[Round 32](round32/result.md) records nonstack metadata and recovered-fault dispatch, 25056 metadata/fault, 69264 access-dispatch and 42240 load-routing comparisons, two indexed first-load processing-limit refusals, unchanged 20/43 cohort counts, and comparison-site mappings at 0x24fc and 0x22d8. The production candidate is saved unlanded.

[Round 34](round34/result.md) records generic access-classification scoping, 1,351,680 value/read-route comparisons, two indexed first-load processing-limit refusals, unchanged 20/43 cohort counts, and source mappings at 0x1d14 and 0x2638. The production candidate is saved unlanded.

[Round 35](round35/result.md) records direct read-tag dispatch and its recovered indexed refusals. [Round 36](round36/result.md) records direct write-tag dispatch, 1,966,080 semantic comparisons, one equivalent retained refusal and one indexed first-load refusal. The retained cohort remains 20/43; both candidates are saved unlanded.

## Round37: direct arm64 read dispatch

Candidate b0d6fe0b2f replaces intermediate read-source classification with the exact base/tag/width predicates; 5,406,720 semantic comparisons passed. Both newly generated B differed; each had one indexed Spark1 load and reached the processing limit (post-BGQq50 B11211; post-H1lcV9 B10346). Cohort 20/43 -> 20/43. Production saved, unlanded; see [round37/result.md](round37/result.md).

## Round38: unsigned subtraction carry bounds

Landed `9131b9adbc` captures native SUBS operands through the adjacent carry branch and keeps its result and NZCV. 1,589,824 semantic comparisons passed. post-H1lcV9 accepted (1,809,375 processed; stack 376 B); post-BGQq50 refused at B225 for a stack write at -528. Both changed B had one indexed Spark1 load. Cohort 20/43 -> 21/43. See [round38/result.md](round38/result.md).

## Round39: doubleword store address lifetimes

Four candidates generated and loaded only post-BGQq50, one indexed load per changed B. The final candidate passed native 0xb8 and refused at B4778, native 0xd14, with a 32-bit spill at -520 (3,253 processed; stack 504 B). 5,200 byte/tag comparisons and 33 BPF store compilation cases passed. Cohort 21/43 -> 21/43. Production saved and worktree dropped; see [round39/result.md](round39/result.md).


## Round 40: read temporaries

Three candidates generated and loaded only post-BGQq50, one indexed load per changed B. The final candidate reached native 0xda8 and refused at B5153 with an 8-byte spill at -544 (3,104 processed; reported stack 512 B). Memory-read, dispatch and helper-output semantic cases passed. Cohort 21/43 -> 21/43. Production saved and worktree dropped; see [round40/result.md](round40/result.md).

## Round41: ARM64 memory temporary lifetimes

Landed `e7387d295d` recovers the round40 memory temporary patch on master with packed slot tags. post-BGQq50 accepted (4,283,439 processed, stack 480 B); master-only B refused at B5388 with an 8-byte spill at -520 (8,079 processed). Each changed B had one indexed Spark1 load. Cohort 21/43 -> 22/43. See [round41/result.md](round41/result.md).

## Round42: remaining-cohort generation

The 43-request cohort has 22 retained acceptances and 21 remaining requests. Generation started at pinned master 0e23777faf with two arm64 workers and one x86 worker. No new B verdict is recorded yet; counts remain 22/43. Driver PIDs, estimated completion times and exact comparison/first-load continuation are in [round42/result.md](round42/result.md).
