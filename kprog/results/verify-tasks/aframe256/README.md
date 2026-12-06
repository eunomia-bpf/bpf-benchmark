Typed register-pair continuation: frontend memory limit

Request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r (Tracee).
Candidate commits, saved and unlanded:
- 5be964e9c55463d30f82b83765c671a431a48d39 Preserve typed register pairs across arm64 copy lowering (predecessor).
- 57257ccb40 Materialize arm64 register pairs before reconstruction (this continuation).
Combined candidate: kprog/verifier_shaping.py +83/-1 lines and one freeze-open.tsv evidence row. Landed production changes: zero.

The candidate retains typed X10 and X9's tag over the copy helper, then reconstructs X9 before the handled branch and fallback. Native 0x3cc4 has the proved full-width X9=X10-16 relation; the native body mentions neither register, and its exits are 0x3ce4 and 0x3e3c (aframe254 instruction evidence). The continuation uses canonical read-into operations and temporaries before canonical writes. Its 11 CFG cases and 1,980 payload/tag/materialization cases pass. The generated source has 83,477 lines and five register-pair save sites; emission-evidence.json records the first site's materialized and pointer reads before the handled branch. It does not assert a bytecode frame measurement.

Generation runs, retained separately:
- B source 5be964e9c5: generation error, 69.1 s, frontend exit status -6 and LLVM out of memory.
- B source 57257ccb40: generation error, 70.1 s, frontend exit status -6 and LLVM out of memory at generated C line 83477, column 1, spelling arm64_sim_local_bpf.h:2988:29.
Both used the task worktree's gen.py, CPUs 8-19, one worker, and a 6 GiB generation-process virtual-memory limit. The second attempt changes the candidate's nested expression expansion. Logs and generation identities are retained in this receipt and /workspaces/kprog-raw/aframe256/.

Neither attempt produced a B object. New bsame comparisons: zero; vindex claims: zero; checker loads: zero. Rounded call-chain sizes remain unmeasured for these candidates. The retained B at de4b93ea1d stays refused at B36012, processed 16777217, reported caller/helper stack 464+40 B (vlog.py summary). That retained stack pair rounds to 480+64=544 B; the requested candidate target remains at most 512 B. No acceptance was regenerated or reloaded.

Counts before -> after (carried-forward application counts; no census refresh):
bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1;
otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 140/169 -> 140/169;
arm64 total 264/349 -> 264/349; named request 0/1 -> 0/1.

The aframe256 worktree was saved and dropped at 2026-12-06T23:15:03Z:
/workspaces/kprog-raw/worktrees-saved/kprog-aframe256-20261206T231503Z.
Generation PID 584707 ended; there are no pending generation jobs or new claims. The predecessor transfer server PID 562272 remains untouched and has no scheduled load jobs.

Exact next step: restore the saved candidate in a fresh task worktree, inspect and reduce frontend expansion/state construction for this named request under the prescribed 6 GiB limit, and generate B. Once generation succeeds, measure every 32-byte-rounded call chain (at most 512 B), compare with the retained B using bsame.py, claim any changed B, perform its first 16 GiB arm64 guest load, add its verdict, and land only if this named request gains. Blocker: frontend memory exhaustion before bytecode emission, not a new checker verdict.
