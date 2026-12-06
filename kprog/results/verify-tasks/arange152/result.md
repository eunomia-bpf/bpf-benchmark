Candidate commits (unlanded):
26279d88d5 Shorten copy-tail value lifetimes and select only the updated tag word.
fbeb27cf07 Limit dynamic tag updates to the selected word.

Collected the existing arange151 diagnostic once, with no diagnostic rerun. ffac362139 post-fSeJSO: refused at B60562, processed 16,777,217, frame 472 B. Complete counters: 69,038 slots, 7,196 visited, zero sequence gaps. Leading measured group P0x16b4 contributes 4,955,334 visits; P0x1680 contributes 1,876,737. Collection server 383720 already exited.

Removed source objects __a64_tail_saved_q, __a64_tail_saved_tag, __a64_tail_raw, __a64_tail_pointer, __a64_tail_tag, __a64_tail_source and __a64_tail_read_cursor. Reads use the original architectural emitters. Dynamic tag updates select one fixed-offset word. The predecessor did not retain physical frame-slot metadata; source declarations are named without assigning them machine spill-byte counts.

Semantic checks: 98,304 packed-tag cases, 32,228 bounded tail traces and 860,160 ordered residual-tail traces passed. Python compilation checks pass. Verification source c65d03ba6587a59916d4e33853e8757c12664b10; candidate source fbeb27cf070f87ec5023583e6be863286b239244.

The first post-fSeJSO B has 48,998 executable slots and a 472 B frame. bsame.py reports different from arange150. Shared lookup reuses arange147's refusal at B36279, processed 16,777,217; no reload. post-pzCbRM generation also finished; final comparison is queued with the pair.

Background generation launcher PID 398929, gen.py PID 398931, pipeline PID 408548. Raw output /workspaces/kprog-raw/arange152/. Expected pair generation completion around 2026-12-06 21:45Z (predecessor took 635–640 seconds). Pipeline automatically compares all four B, claims only different eligible B without retained verdicts, and queues first loads through spark-relay/req/arange152-1.sh. A claim exit 0 retained or 3 busy stops loading that key. Guest memory is 16 GiB; only generation has the 6 GiB process limit. If queued, load-server.pid gives the local server PID (port 19852), and Spark worker.pid / guest.pid live under /home/yunwei37/kprog-verify/arange152-load/.

Exact next step: inspect generation-exit.txt, pipeline.ready or pipeline.error, candidate-comparison.json, load-records.json and relay response arange152-1.out/.rc. Do not regenerate completed requests or repeat claims. Collect each existing first-load result, summarize its log with vlog.py, and look up any sibling key previously busy. If named acceptance gains exist, land arange152 with wt.sh land; otherwise save/drop it. Commit completed receipts with csub/commit.sh. Stop only this task's load-server PID after all collections. Active worktree /var/tmp/kprog-worktrees/kprog-arange152, created around 21:26Z; remove by 00:26Z at latest (3-hour TTL).

Counts before -> retained after: Tetragon 0/17 -> 0/17; Tracee 1/6 -> 1/6; arm64 census reference 263/349 -> 263/349. No production change landed; no new first load has yet occurred in this session. Pending dependency: the two larger LLVM generations and any first loads they enable. This session ends under the no-wait rule.
