aframe136: specialized arm64 copy-tail continuations

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Tracee named cohort: before 0 accepted / 1 refused; after 0 accepted / 1 refused.
Other applications: zero generations and loads. Application totals remain with the coordinator census.

Production candidate: 4e4d7979351d97d4b73c1e7ebbac2721a71badcb — Keep arm64 copy-tail loads beside their specialized stores (unlanded).
Verification-code commit: 4e4d7979351d97d4b73c1e7ebbac2721a71badcb.
Initial candidate 9ff8e6f39b restored the coordinate, scalar and counted-copy chain. Follow-up 4e4d797935 restores the remaining c3553ab386 packed-tag and grouped-fill header. Embedded constant-offset loads now continue into the adjacent specialized store. The same load macro retains success and recovered-fault results; native stores, register updates, flags and exits retain their order and values.
Focused check: 264 tail cases and 396 adjacent constant-offset load/store pairs; every load and its following store use the same immediate offset. The test catches the former explicit jump to a generic store.

The aframe135 diagnostic archive lists cleanly. Spark1 PID 1812372 exited and its driver reports upload completion. Guest LOAD_STATUS:0 and power-off are recorded. Upload server PID 274764 was stopped after its command line matched the owned server.
Diagnostic prefix: 768,633 instruction visits across 13,238 B indices. Leading P ranges: P0x332c 58,917 visits, P0x3318 56,547, P0x2e04 55,269, P0x3304 36,494. B16887-B16896 include 1,402 visits per instruction at P0x2f34/P0x2f38 with byte-copy offsets 0,2,...,30.
B25327 at generic P0x3304 was visited 928 times and reloads fp-232 values 0,8,16,24,32. The rendered specialized P0x3314 load is followed by goto arm64_l_3318 before its immediate store; P0x3300 and P0x3328 have the same global continuation. This is the measured continuation loss addressed here.
The retained B at c3553ab386 keeps its indexed refusal: 16,777,217 processed instructions, 440-byte frame, stop B24753 / P0x3314. The diagnostic adds no ordinary load and does not change that verdict.

Candidate verdict: pending.
No new ordinary load result is available at this receipt. Initial generation at 9ff8e6f39b ended before producing B: grouped-fill word undeclared; generation2 uses the restored saved header.
Stages: {"bsame.txt": "pending", "claim.rc": "pending", "generation.rc": "1", "generation2.rc": "pending", "load-next.rc": "1", "load-next2.rc": "pending", "postprocess.done": "pending", "worktree-drop.rc": "pending", "worktree-land.rc": "pending"}.
Workspace jobs: {"generation": {"exists": true, "pid": 290446}, "pipeline": {"exists": true, "pid": 290447}}.
Spark1 first-load driver: relay request pending; outputs /home/yunwei37/kprog-verify/aframe136-load/. Upload port 19736; expected archive /workspaces/kprog-raw/aframe136/aframe136-batch-136-result.tar.gz.
Expected completion: approximately 2026-12-06T02:22Z, subject to generation, relay and guest completion. Raw logs and indexed evidence remain under /workspaces/kprog-raw/aframe136/.

Exact next step: Read generation2.rc, load-next2.rc, claim.rc and postprocess.done. The prepared pipeline compares with retained B, claims a changed key, queues exactly one Spark load, records its indexed verdict, and lands an acceptance or saves/drops a refusal. Resume the first incomplete stage only; never repeat an indexed load. If the Spark request is running, read its driver.log after completion.
Blocker: the candidate has no landed acceptance at this receipt.
No timing measurements were run.
