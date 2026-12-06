Arm64 scalar replacement and promotion measurement, aframe176

The retained post-5VMIVk input from source 465f9495fad3d0695068ef58c4e1bc99cd1cd365 is 84,983,744 bytes of unoptimized bitcode. The unchanged task checkout was 7730c37fee. Production changes: zero. The task measured LLVM passes only; no B was generated, compared or loaded, and no checker claim was made.

Under a 6,291,456 KiB address-space bound, opt-18 -sroa-skip-mem2reg '-passes=function(simplifycfg,sroa)' completed in 29.87 seconds with 2,611,380 KiB peak RSS. It wrote /var/tmp/kprog-tmp/aframe176/sliced.bc, 91,307,516 bytes. Scalar replacement completes under the bound when promotion is omitted. This observation leaves the following promotion/O2 phase to measure; it does not establish completion of O2 under the bound.

The separate opt-18 '-passes=function(mem2reg),default<O2>' process is running at receipt time. Its last recorded pass is PromotePass on trusted_arm64_arm64_sim_xdp (6,280,600 instructions). Its final peak and return code are pending. phase-measurements.json is a dated snapshot; raw phase logs and phases.tsv remain authoritative when the worker finishes. Recompute the summary with python3 /workspaces/kprog-raw/aframe176/summarize.py.

The streamed LLVM instruction analysis completed successfully. sliced-instructions.json records 707,588 allocations, including 512,097 i64, 89,902 i8, 53,650 pointer and 51,758 i32 allocations. It records 42,144 PHIs across the module before promotion. The entry pass instruction count and module instruction histogram have separate scopes. No full textual IR was stored or printed.

requests.tsv contains the 20 remaining requests (13 Tracee and 7 OTel), excluding the previously indexed post-Lm0pa5 refusal. The shared verdict-index snapshot has zero records for these request ids. No accepted request was regenerated or loaded. The task checkout was unchanged and saved and dropped at 2026-12-06T10:51:49Z; the running experiment uses installed LLVM and retained bitcode, with no dependency on the removed checkout.

Counts carry forward aframe171's fixed 349-manifest snapshot. This task adds zero indexed acceptances and zero indexed refusals. Indexed coverage remains 260/326; acceptance remains 260/349.

| Application | Before accepted/manifest | After accepted/manifest |
| --- | ---: | ---: |
| bcc | 23/23 | 23/23 |
| cilium | 27/28 | 27/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 137/169 | 137/169 |
| All | 260/349 | 260/349 |

Exact next step: after /workspaces/kprog-raw/aframe176/phases.tsv contains promotion, run summarize.py and record the measured peak, exit code and final pass. If promotion/O2 completes under the bound, integrate the measured pass split together with the previously measured bounded frontend route in a fresh task worktree; preserve BTF function/type metadata, compare the two prescribed retained refused B with bsame.py, then generate the 20 requests under the bound. Claim each changed B before its single 16 GiB guest load and add its verdict. Land only a tested change that gains on the named requests. If promotion fails, the measured pass and sliced-instructions.json identify the allocation input for changing handler/state expansion. The predecessor's nodebug input is diagnostic; no metadata-preservation check or production implementation is represented as completed here.

Background jobs: worker 82168, GNU time 82825, opt-18 82826. Expected outputs: /workspaces/kprog-raw/aframe176/promotion.log, promotion.time, phases.tsv and done.rc; successful bitcode /var/tmp/kprog-tmp/aframe176/frontend.bc. Start time approximately 10:49Z; completion time is not yet measured. Instruction-analysis worker 83698 has completed. The only remaining task action depends on the running measurement, so the session ends under the no-wait rule.

Blockers: the final promotion/O2 measurement is pending. The 20 requests still lack B under the 6 GiB generation bound. Two-request bsame comparison, cohort generation and first loads remain after a production implementation. No source change was landed.
