Task xlsframe18, 2026-12-05T14:14:13.207585+00:00. Named cohort: Tracee post-LSEu4v before 0 accepted / 1 refused; at this receipt 0 accepted / 1 refused, candidate generation pending. Other applications: zero generation and zero loads. Application-wide counts remain with the coordinator census. This session issued zero ordinary loads and zero diagnostic captures before the receipt; the running pipeline may subsequently record its first candidate verdict.

Saved and dropped xlsframe11 to /workspaces/kprog-raw/worktrees-saved/kprog-xlsframe11-20261205T140725Z. Created xlsframe18 at a7b11ad7b4, restored its 13 saved dependency commits, then committed e52a9d1bd0999104541f3de3a13cafcdf3c7967d: Represent fallback byte-copy positions with numeric iteration. New helper production delta +19/-8; freeze-open.tsv +2/-0. The complete restored candidate delta is:
17	0	kprog/docs/freeze-open.tsv
186	9	kprog/verifier_shaping.py
31	0	kprog/x86/packet_bounds_ir.cpp
46	19	kprog/x86/verifier_shaping.h

Restored and new commits:
3fb902cc28 Restore native extent and direct branch lowering for frame analysis
f03deac474 Pack private byte cells into unused scalar spill space
0122936fce Preserve source intervals across affine sign comparisons
c48df2c983 Keep Tracee numeric byte copying in the existing helper
c35afdaddc Keep private byte cells separate from scalar spill intervals
ea3ed8d39b Fold exhaustive constant-PHI dispatch before frame allocation
814dee527a Preserve affine sign intervals across independent native writes
823414a42b Use the bounded scalar loop in the outlined byte copy
914979418b Return byte-copy results outside numeric iteration state
e7b5c1ebc5 Preserve byte-copy semantics when numeric iteration is empty
daf57ac6f9 Preserve the full-width byte-copy bound across iterator spills
4b66d001c3 Preserve proven byte-copy offsets at each store
e42675cb22 Restore the proven byte-copy count before scalar iteration
e52a9d1bd0 Represent fallback byte-copy positions with numeric iteration

The new scalar fallback restores the proven count and represents positions in numeric chunks while preserving each recovered byte read, ordered write, first-zero exit and packed count. Kernel source vendor/linux-framework/kernel/bpf/bpf_iter.c:780-788 rejects a numeric range exceeding BPF_MAX_LOOPS; include/linux/bpf.h:2263 defines that range as 8 * 1024 * 1024. Each new chunk is at most 1U << 23, including unsigned bounds above INT_MAX. The existing outlined helper remains the sole .text helper. Its original numeric loop and zero-range fallback remain present. Design sentence followed: a once-verified, faithful ISA interpreter specialized to the target native code. The stock checker is unchanged.

Prior retained B at 35d4a31b56, from xlsframe17/fix, remains refused at B680123 after 16,777,217 processed instructions, stack 480+48. Its prior verdict and logs are retained. The new candidate's rounded chain depth is still to be established by its own load. Nothing is landed and no new acceptance is claimed.

Validation: git diff --check passed. Native C harness compiled with cc -std=gnu11 -O2 -Wall -Wextra; 2112 copy cases passed: bounds, zero positions, recovered faults, forward overlap, return values and read counts. It uses the current helper bodies and covers zero positions, recovered faults, forward overlap, result/read counts, an initially empty iterator, high unsigned bounds and complete copies crossing 8 MiB and 16 MiB chunk boundaries. Raw source and logs: /workspaces/kprog-raw/xlsframe18/copy-check.c, unit-build.log and unit.log. Unit binary was removed. No repository test was added.

Running pipeline PID 934385; generation PID 934387; state generating since 2026-12-05T14:12:21.369775+00:00. Generation estimate 14:25Z and whole-pipeline estimate 14:30Z, estimates only. Raw directory /workspaces/kprog-raw/xlsframe18/fix/. Worktree /var/tmp/kprog-worktrees/kprog-xlsframe18, created about 14:07Z, expires about 17:07Z; land or save/drop by 16:37Z. Only generation has the 6 GB virtual-memory limit, on CPUs 8-19. Guest loads use CPUs 8-11 outside that limit. Pipeline compares against xlsframe17 with bsame.py, stops for same B or claim exit 0/3, otherwise loads changed B once and records vindex add. Tooling commit c65d03ba6587a59916d4e33853e8757c12664b10. Pipeline and generation wrappers are retained in fix/pipeline.py and fix/generate-capture.py. Compressed generated source is retained before gen.py removes intermediates.

Exact next step: read fix/pipeline-status.json, generate.exit, bsame.log, claim.log, index-add.log and verdicts/*.json, then summarize the first verdict with coordinator/tools/vlog.py. Do not regenerate or reload completed B. If accepted, verify the frame-chain result and land with wt.sh land xlsframe18, then record the landed hashes and request gain. If refused, use the allowed once-per-B state capture from /workspaces/kprog-raw/xlsframe13/diagnostic/run.sh with its state_log.c; map the refusing instruction against fix/post-LSEu4v.bpf.c.gz and fix/gen/*/trusted_x86.bpf.o, and continue on that measured instruction. Keep this worktree while its generation runs. The receipt ends at the running-job boundary required by COMMON.md.

Related implementation evidence for the coordinator: e5d5a24bb7 uses signed-maximum chunks (0x7fffffff), above the kernel numeric iterator limit. This task uses 8 MiB chunks; any continuation taking e5d5a24bb7 for other requests should preserve this kernel range contract as well.
