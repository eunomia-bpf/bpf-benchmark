Arm64 generation memory investigation, aframe171

Generation and verification source: 465f9495fad3d0695068ef58c4e1bc99cd1cd365, on master. Production changes: zero lines. This bounded step records the measured allocation cause for the 21 requests from aframe168 (14 Tracee, seven OTel). Raw evidence lives under /workspaces/kprog-raw/aframe171/.

| Request and compiler phase | Peak RSS, KiB | Address-space limit, KiB | Result |
| --- | ---: | ---: | --- |
| post-5VMIVk original frontend | 7231080 | 12582912 | completed |
| post-Lm0pa5 original frontend | 5532420 | 12582912 | completed |
| post-Lm0pa5 original O2 | 8597456 | 12582912 | completed; B generated |
| post-Lm0pa5 separate preprocessing | 540356 | 6291456 | completed |
| post-Lm0pa5 preprocessed frontend | 4812612 | 6291456 | completed |
| post-5VMIVk separate preprocessing | 697744 | 6291456 | completed |
| post-5VMIVk preprocessed frontend | 6124024 | 6291456 | allocation error, signal 6 |
| post-Lm0pa5 separate simplifycfg | 2979672 | 6291456 | completed |
| post-Lm0pa5 O2 after separate simplifycfg | 6185480 | 6291456 | allocation error, signal 6 |
| post-5VMIVk preprocessed frontend, lifetime markers omitted | 6134488 | 6291456 | completed |
| post-5VMIVk O2, lifetime markers omitted | 6188344 | 6291456 | allocation error, signal 6; maximum child RSS for generation |
| post-5VMIVk frontend, entry debug emission and lifetime markers omitted | 4665532 | 6291456 | completed |

The last experiment's O2 process terminated with signal 6 at 6168508 KiB peak RSS. Its last pass is SROAPass on trusted_arm64_arm64_sim_xdp with 6473928 instructions. sroa-allocation.json records the allocating pass and retained input. These are compiler experiments; the production generator stays at the named source. GNU time records an Exit status field of 0 beside signal-6 termination in two records. measurements.json records both fields; command return codes and termination signals determine completion.

post-Lm0pa5 has 6617 generated native instruction labels, 160447132 bytes of unoptimized bitcode, 636053 alloca records, 1457472 branch records, 1524579 load records and 980334 store records. Its generated C has 28214 macro definitions. instruction-evidence.json records these measurements. Separating simplifycfg produces 144476712 bytes of bitcode.

post-5VMIVk's lifetime-marker experiment has 5806698 debug locations in the unoptimized IR. The source-location histogram associates 13056 IR instructions with generated native label P0x1124 (register-width writes), and 13008 with each of P0x7d8, P0x7e4 and P0x7e8 (known-op operations). no-lifetime-instruction-hotspots.json retains the twelve largest groups, source lines and operation macros. The mapping uses the nearest generated native label to each DILocation line. This localizes the frontend allocation cost to expansion of instruction handlers and their declaration/debug state. The O2 allocation peak remains a separately measured compiler phase; no checker instruction exists for an allocation error.

One B is retained from the 12 GiB measurement: post-Lm0pa5, canonical digest /workspaces/kprog-raw/aframe171/measure2-o2/arm64_qemu_corpus_19700101_000002_713901-post-Lm0pa5/trusted_arm64.bpf.o. o2-record.json carries the actual canonical digest, B path, context, source and verification identities and the vindex reservation. The digest in that JSON is authoritative. No earlier retained B exists for this request. Its vindex claim returned 1, reserved, key 6dc2a8fc5572a6895744fe9e6bebc83684828aeec966eec8543f06e489829d73. The first checker result is now indexed: refused at B38287, R2 interval outside the allowed memory range, processed 21540 instructions, stack 248 bytes. The index add released the reservation.

The aframe171-000 Spark invocation returned load-error before opening B: artifacts.json named the producer's measure2-o2 path, while the transferred object was under gen. The ENOENT log and result archive remain retained; there was no checker load. aframe171-001 corrects the artifact paths, uses a fresh guest output directory and the existing claim, and completed the first checker load in a 16 GiB guest outside the generation bound. Its collector validated the image, input archive, verification binary and verification script identities before adding the refusal. The relay request aframe171-4.sh started Spark worker 1916540. The predecessor invocation is not a checker verdict.

The empty loose object 93296a68e5781fda22fde813d6e5ef1d1127f1e0 was recovered from the retained xtetlimit91 README after checking its exact Git blob hash. object-recovery.json records the source path, byte count and recovered identity.

Counts carry forward the aframe168 349-manifest snapshot. This step has zero new indexed acceptances and one new indexed refusal; concurrent work keeps its own receipts. Indexed baseline: 260/325 accepted before, 260/326 after this cohort; manifest baseline: 260/349 accepted before and after. The cohort contains 20 allocation-error requests and one indexed refusal. The per-application table records this task's changes against the fixed snapshot, and preserves every earlier acceptance.

| Application | Before accepted/manifest | After accepted/manifest |
| --- | ---: | ---: |
| bcc | 23/23 | 23/23 |
| cilium | 27/28 | 27/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 137/169 | 137/169 |
| All | 260/349 | 260/349 |

The unchanged task worktree was saved and dropped at 10:41Z. The remaining experiment uses /usr/bin/opt-18 and its already-produced bitcode under /var/tmp/kprog-tmp/aframe171/nodebug; it does not use the removed worktree. No source change was landed, and no accepted request was regenerated or loaded. Two retained-B comparisons and the 21-request generation follow the production fix; no such comparison is represented as completed here.

Exact next step: use the retained /var/tmp/kprog-tmp/aframe171/nodebug/unoptimized.bc to isolate scalar replacement from promotion under the 6291456 KiB bound. First run opt-18 -sroa-skip-mem2reg '-passes=function(simplifycfg,sroa)' INPUT -o sliced.bc, then a new opt-18 '-passes=function(mem2reg),default<O2>' sliced.bc -o frontend.bc, recording each process's peak and pass log. The installed LLVM advertises sroa-skip-mem2reg. If this still exceeds the bound, change the expanded handler/state representation for the measured SROA input. Make the generator implementation in a fresh task worktree, retain BTF function/type metadata, compare two retained refused requests with bsame.py and generate only the named requests without retained acceptance. New B gets one claimed checker load; the post-Lm0pa5 B in this receipt is already indexed and gets no further load. Land a tested source change when named requests gain.

Background jobs: none. Both diagnostics and the Spark first checker load are complete. Collector 68935 finished; the task's HTTP server 65493 was stopped after collection. Spark worker 1916540 completed aframe171-001. Compiler intermediates remain under /var/tmp/kprog-tmp/aframe171/ for the next phase experiment. The unchanged worktree was saved and removed at 10:41Z; its saved record is /workspaces/kprog-raw/worktrees-saved/kprog-aframe171-20261206T104109Z/.

Blockers: production generation under 6 GiB remains unresolved for 20 requests. The measured allocating pass is SROA on 6473928 instructions. The measured post-Lm0pa5 B retains its stock-checker interval refusal. No generator implementation was landed, and no timing, performance or paper work ran. This bounded step completes the prompt's measured-cause endpoint.
