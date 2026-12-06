# Scalar LEA specialization: indexed verdicts and instruction evidence

Candidate `abb55f21ab00ed3ea657a3442da935de519d00d2` generated both named requests successfully in xtetlimit105. Its load driver finished successfully. Generation and load outputs remain under `/workspaces/kprog-raw/xtetlimit105/`.

| Application | Retained landed acceptances before | After | Named requests |
| --- | ---: | ---: | --- |
| Tetragon | 0/14 | 0/14 | post-13aOPX, post-1O5BCt |

B at `abb55f21ab` was refused for post-13aOPX after 16,777,217 processed instructions, at B30338, with a 512-byte frame. The preceding bsame comparisons against xtetlimit103 reported different B for both requests. The first indexed load was made for post-13aOPX; post-1O5BCt reused its retained refusal. This session summarized that load with vlog.py, compared the two retained objects with bsame.py (same), and obtained retained refusals with two read-only indexed lookups. There were zero generations and zero loads in this session. The other twelve requests were outside this no-gain continuation step.

`instruction-summary.json` records the BTF mapping of B30338 to P0x1d41, `lea rax,[rsi+rbx]`. The source contains the scalar specialization at this address. The instruction at the processing-limit boundary is a 64-bit stack load from frame offset -360. The reconstructed source matched 2,531 generated-source BTF records; the exact boundary line aligns two lines earlier in the reconstruction. Incoming source analysis gives scalar tags for RSI and RBX. The measured result remains a processing-limit refusal after scalar LEA specialization. The boundary identifies where processing stopped; a state-growth cause has not yet been established. `instruction-evidence.json` retains the surrounding mappings and source states; `instruction-window.json` retains the bytecode window and a histogram restricted to the existing standard log.

The load used launcher commit `abb55f21ab` and guest verification source commit `42fcceacadeccb063f960d8a1beeaca6b036c403`; its verification binary SHA-256 is `8451b86df974ec724cf3c7ebcf1d354b4b90aa89002c191351c9dfd218929a96`.

No production changes landed. The predecessor candidate was saved to `/workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit105-20261206T135803Z/`. Both xtetlimit105 and xtetlimit106 worktrees were removed. `cleanup.json` records compiler-product removal; raw logs and verdicts remain in their run directories. The diagnostic pipeline described below remains active.

Next step: read the permitted single full-state diagnostic already started for the indexed B of post-13aOPX at abb55f21ab, then histogram states and map the dominant instruction to P. Preserve its indexed refusal. Use that evidence to choose the next semantics-preserving lowering change in a fresh task worktree on current master, restoring the saved candidate dependencies there if needed. Generate only the still-refused named requests, compare with retained B, and load only changed unclaimed B once. The stock checker, native comparisons, modulo-2^32 arithmetic and stack lifetimes remain the required semantics; the frame stays at most 512 bytes.

Blockers: none external. The candidate has no named gain and remains saved rather than landed.

A diagnostic-only capture started at 2026-12-06T13:59Z as pipeline PID 55270, with a 16 GiB guest on CPUs 12-19 and no generation memory limit applied to the guest. Expected finish is approximately 2026-12-06T14:10Z. It uses the existing successful x86 capture implementation, the retained object, and xtetlimit105's one-request manifest and inner-map shapes. This is the permitted processing-limit state diagnostic; it preserves the indexed refusal and adds no replacement verdict. The guest created its verification-run marker after a debugfs mount message. Outputs are `/workspaces/kprog-raw/xtetlimit106/diagnostic/{exit,analyze.exit,histogram.json,full-state.log.gz,driver.log,verdicts/}`. The analysis compresses the full capture after writing its histogram. The next continuation reads these outputs without starting another diagnostic load.
