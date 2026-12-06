aframe137: arm64 copy-tail candidate generation outcome

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Tracee named cohort: before 0 accepted / 1 refused; after 0 accepted / 1 refused.
Other applications: zero generations and loads; full application counts remain with the coordinator census.

Saved production commits, both unlanded on origin/master:
9ff8e6f39bbd8f4b5a5ca4b626e6b29c13c8b1f4 — Keep arm64 copy-tail loads beside their specialized stores.
4e4d7979351d97d4b73c1e7ebbac2721a71badcb — Restore saved arm64 packed-tag and grouped-fill definitions.
Generation and verification-code source: 4e4d7979351d97d4b73c1e7ebbac2721a71badcb.
The predecessor's focused test records 264 tail cases and 396 adjacent constant-offset load/store pairs.

Generation2 ended after 220 seconds with exit 1. opt-18, running function(simplifycfg),default<O2>, terminated with signal 6 under the required 6 GB generation limit. Its recorded diagnostic is LLVM ERROR: out of memory; Allocation failed. The stack names llvm::PromoteMemToReg and llvm::SROAPass::run.
The generation script wrote gen2eration.rc rather than generation2.rc. This session copied the recorded exit 1 to generation2.rc; the existing pipeline then exited at its success assertion and recorded load-next2.rc=1.
No candidate B was produced: bsame, claim, Spark load, index-add and acceptance landing were never reached. There is no new candidate checker verdict or frame measurement.

Read-only index lookup confirms the retained c3553ab386 B is refused, with one matching load. vlog reports B24753, 16,777,217 processed instructions and a 440-byte frame; the predecessor maps the stop to P0x3314. That indexed verdict remains with its original B.
The aframe136 diagnostic measured specialized copy-tail loads continuing into generic stores at P0x3300, P0x3314 and P0x3328; the saved candidates address those continuations. This remains the recorded lowering problem.

wt.sh drop aframe136 exited 0, saved both commits and removed the worktree. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-aframe136-20261206T033406Z/.
Raw generation logs remain under /workspaces/kprog-raw/aframe136/gen2/; stage-summary.json and copied failure evidence accompany this receipt.
Background generation, pipeline and Spark jobs: none started or left running by this continuation. No postprocess.done exists because no load reached postprocessing.

Exact next step: restore the saved candidates in a fresh task worktree; inspect SROA/PromoteMemToReg allocation growth in this request's lowered IR and reduce its promotion memory with a semantics-preserving lowering change within the 6 GB limit. Generate from the committed change, compare with the retained aframe134 B using bsame.py, claim only a different B, load it once, index the result, then land an acceptance or save/drop the candidate.
Blocker: candidate bytecode generation exceeds the permitted process memory limit. No production source changes or timing runs were made in this continuation.
