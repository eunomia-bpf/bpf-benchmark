# Narrow arm64 stack scalar candidate: generation receipt

Session aloopexit7, 2026-12-03 UTC, continuing aloopexit6.
Generator base: 08e52a5a54b5d7d475ef9697425cbedddba98b71. Verification-tool source: 7af777daa2130dff6b77289e410a0e3e1cdbb473.
The saved changes affect arm64_sim_local_bpf.h only. They implement
narrow scalar views and overlapping updates of the existing saved-word
representation. Fixed-offset reads select the scalar before arena byte reads;
dynamic writes retain tag invalidation. The design basis is design.md step 2:
the faithful interpreter is specialized to P to produce B for the stock verifier.

| Application scope | Before accepted | After accepted | New loads |
| --- | ---: | ---: | ---: |
| Tetragon named requests | 1/15 | 1/15 retained | 0 |
| Tetragon whole application | census-owned | census-owned | 0 |

The 14 target requests share one input group represented by post-5sOQk2.
Their retained logs stop at B10693 with 16,777,217 processed instructions,
stack depth 384. post-EeZd6b retains acceptance at 3,538,959 processed
instructions. vlog.py summarized the retained logs; the register/branch
slice at aloopexit/session5/post-5sOQk2-register-tail.txt identifies the
byte reconstruction. No retained B was loaded again.

The inherited candidate failed while llc-18 emitted its ordered MIR as an
object (SIGSEGV). Session7b changed the candidate to retain scalar views only
for compile-time fixed offsets and select them before byte reconstruction.
post-5sOQk2 again failed at the same backend stage after 183.1 seconds.
post-EeZd6b generated successfully in 4.1 seconds. The crash trace reaches
MCAssembler::layout, MCAssembler::Finish, MCELFStreamer::finishImpl and
AsmPrinter::doFinalization. The two intervening internal frames have no
symbols in the installed library. The exact compiler defect remains open.
This is a generation failure; there is no new checker verdict or established
P-side defect. pack7 stopped on that generation failure.

The host and saved-scalar representations passed byte-reference checks for
overlapping 1/2/4/8-byte accesses, crossing writes, alias invalidation, and
fixed-offset 32-bit flag updates. Logs are test7-host.log and test7-cache.log.
One session7 generation was interrupted before a source revision was applied;
it produced no load. Raw attempts and their records remain in this directory.

Production commits: none. The unlanded candidate is preserved in
candidate7.patch and worktrees-saved/kprog-aloopexit6-20261203T045556Z/.
wt.sh drop aloopexit6 removed the worktree; no generator change was landed.
compiler-crash7.txt and compiler-symbols7.txt preserve the backend evidence.
generation-summary.tsv records object status and digests.

Next: isolate the llc-18 failure for post-5sOQk2 while preserving the narrow
stack representation. Start from candidate7.patch, gen7b/*post-5sOQk2/cache.json,
generate7b.sh, and kprog/arm64/trusted_specializer.py. Capture the before/ordered
MIR during generation before gen.py removes compiler products, then compare
backend compilation before and after loop layout to locate the failing stage.
The 14 fresh per-request loads and fresh post-EeZd6b control load remain.
post-Z9ztjU remains its separate copy-loop task.

Inherited task processes 1236208 (pack.py) and 1236209 (serve.py, port 19266)
remain for the coordinator; this session started no Spark guest. The prepared
Spark2 directory is /home/yunwei37/kprog-verify/aloopexit6/ with load7.py.
