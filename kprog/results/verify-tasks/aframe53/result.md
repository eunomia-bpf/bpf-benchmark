# Exact next step

Start a fresh task worktree and apply the saved aframe53 chain through 4185da48f1 from /workspaces/kprog-raw/worktrees-saved/kprog-aframe53-20261205T053138Z. Continue only Tracee post-TNNfTY.

Reduce auxiliary scalar-state branching at the bulk iterator index conversion in kprog/verifier_range_shaping.h:406-410. Start with the current B and retained log under /workspaces/kprog-raw/aframe53/gen-boundary/ and load-results/batch-002/. The checker stops at B65405 (`if w2 s>= 0x0 goto pc+1`), immediately after B65404 loads the signed iterator value; frame1 retains a bounded length in R6 and a map pointer in R7. Its prior two 64-bit stores are B65397 and B65399. Trace that conversion into the generated B and use the native proven fill maximum to retain the offset interval through width conversion, preserving every native store and exit. Candidate direction: keep bounded byte-offset arithmetic at its native proven width before widening the final offset; establish the maximum before selecting that representation. Do not add a runtime check or change the iterator contract.

The caller-clobber reordering at 2f7f8fb415 produced bytecode identical to the previous retained B and therefore received zero loads. The numeric fill subprogram at 4185da48f1 produced different B and received one stock-checker load: refused at the processing limit, 16,777,217 instructions, stack depth 480+16 B. Both new candidates passed 289,344 exact fill comparisons. Neither landed. No native-program semantic cause has been established.

The exact request row is /workspaces/kprog-raw/aframe53/requests.tsv. bsame.py and the shared vindex claim/lookup/add protocol apply before any new B load. Previously accepted requests retain their verdicts without regeneration or reload.

No generation or load PID remains. Workspace generation PIDs 23628 and 30254 finished. Spark1 driver PID 1534792 and guest PID 1534795 exited; driver.rc is zero. Its files remain under /home/yunwei37/kprog-verify/aframe53/.
