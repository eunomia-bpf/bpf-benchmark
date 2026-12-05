Task xlsframe28, 2026-12-05.

Tracee post-LSEu4v: before 0 accepted / 1 refused; after 0 accepted / 1 refused, with generation pending. Other applications: zero generations and zero loads. Application-wide counts remain with the coordinator census. This session has produced no new B and no stock-checker verdict.

The xlsframe27 pipeline did not finish. At 17:03Z its recorded PIDs 1090886 and 1090888 were absent, the xlsframe26 worktree and compiler intermediates were absent, and git retained the worktree registration as prunable. Its pipeline-status.json still said generating and its output directory contained no B. A subsequent transport call reported a missing container task; the next call initially lacked python3 and LLVM tools. Those tools and the guest runtime became available during this session. Persistent candidate commits, raw logs, previous B and checker verdicts remained available.

The existing B at 6a01396565 remains refused: B510218, four-byte stack write at offset -520, 14,301,611 processed instructions, checker stack depth 504+32. The preceding receipt measured main 528 bytes rounded to 544 plus helper 32 bytes, rounded chain 576 bytes. The fresh vlog.py summary agrees with that refusal. No earlier B was loaded again.

Restored the seven-commit candidate series from 753828cdc4..eecf7a6b5b onto current master 4dd3ff8096 in a new xlsframe28 task worktree. Cherry-picking completed without conflicts. Candidate tip is 2c9d1197edcabc05b7aa006bf52932135ae9f2fe. Its source follows design.md:464, correspondence of observable accesses and control flow. The candidate combines the two recovered-read copy widths in the existing private helper frame. The earlier native comparison at eecf7a6b5b retains its 1,062 byte-copy, 36 eight-byte and three chunk-boundary passing cases. This session added no production source changes and landed no production commit.

Replaced only this worktree's runner/build-llvmbpf symlink with an isolated build directory and rebuilt its packet-bounds from the restored source; compiler-build.exit is 0. Started the single-request pipeline at 17:06:27Z, PID 16381; generation PID 16470 was observed active at 17:07Z. Generation alone has the 6 GB limit on CPUs 8-19; guest loads run outside that limit. Expected output around 17:22Z. The pipeline captures generated C and frame intermediates on the persistent volume, measures executable frames, compares with xlsframe26/fix using bsame.py, stops on same B or a retained/indexed claim, loads only a newly claimed changed B once, and indexes a produced verdict. Logs and job-state.json are under /workspaces/kprog-raw/xlsframe28/.

Exact next step: inspect /workspaces/kprog-raw/xlsframe28/fix/pipeline-status.json, generate.exit, frames.log, bsame.log and claim.log. On a verdict, summarize fix/verdicts/*.log.gz with coordinator/tools/vlog.py and check index-add.exit. On acceptance, inspect current freeze evidence and land with wt.sh land xlsframe28. On refusal, continue at the first refusing instruction in kprog/x86/verifier_shaping.h, kprog/verifier_shaping.py and kprog/x86/packet_bounds_ir.cpp, keeping the rounded main-plus-helper chain at 512 bytes or below. Generate only this request, compare, claim and load changed B once. On generation failure, inspect generate.log and gen/*/gen.json before changing source. On load failure without a verdict, inspect load.log and the retained claim; apply no generation memory limit to the guest.

The new worktree was created around 17:05Z and its TTL ends around 20:05Z; land or save/drop it before then. Keep it while its pipeline is active. Candidate commits are listed below. There is no remaining prerequisite failure observed at receipt time; only the active generation pipeline remains. This session ends under COMMON.md's no-wait rule.

2c9d1197edcabc05b7aa006bf52932135ae9f2fe Share the private copy helper frame for both read widths
c6df65098c3f3ab15a8e07e1adceca50cd1f11bb Declare numeric iterator cursor pointers
88f271f3425b4733c286068380718ceac8bf6400 Keep bounded numeric iterator tests in unsigned form
438b8a9296669f2b3e395f975195bbc53d0d7389 Reuse disjoint x86 private frame lifetimes before spill packing
7cf1b3b0066a13f4bca6b9a94d5a67bc47490a5e Retain the proven byte-copy count interval in helper returns
bddcdb12036dddea6c1c79a71033655757309cf5 Initialize byte-copy return lanes through iterator cleanup
985f9755885c5798f77522cd622b79012eb7f2f9 Derive byte-copy positions from bounded numeric iterators
