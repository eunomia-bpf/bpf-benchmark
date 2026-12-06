aframe148: preserve arm64 stack tag-word coordinates
Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Candidate production commit: 0c6acf17dbe1f158b5fbe2d86ce688d779928c19 — Preserve known tag-word coordinates during arm64 stack writes.
Disposition: first-load pipeline active; landed=False, saved-and-dropped=False.
Tracee named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused.
Other applications: zero generations and zero loads. Application totals remain with the coordinator census.

The restored copy-tail chain is followed by one new lowering: capture the tag coordinate before the empty identity asm on the payload index; recognize compile-time zero predicates; use one fixed tag-word access when its word is constant even while its nibble varies. The complete all-word masked update remains the fallback. Architectural payload writes, ownership, register updates and independent return-tag semantics are retained. This follows the faithful-interpreter sentence in kprog/docs/design.md; P, the checker and the execution path have no changes.

Measured local checks: 81,920 executions of the actual tag-update macro match its packed-tag reference for indexes 0..159, tags 0..15 and 32 word patterns each. The BPF bounded-word fixture goes from 88 to 30 instructions and from five tag updates to one (five initialization writes excluded). The fixture covers a 64-byte word range including the requested 40-byte window.

Full request: {"before": {"instructions": 28410, "anchor_instruction_total": 1927, "anchor_frame_stores": 97}, "after": {"instructions": 28092, "anchor_instruction_total": 1787, "anchor_frame_stores": 92}}

B comparison: different: rel .relkprobe/trusted sec kprobe/trusted
Index claim exit: 1 (0 retained; 1 reserved; 3 busy).
Generation exit: 0; generation-only virtual-memory cap 6 GiB.

Exact next step: the detached pipeline finishes generation, analyzes the 12 copy-tail store anchors, runs bsame.py, stops on same, and claims a changed B. Exit 1 packages one Spark first load; the upload handler indexes its result, lands on acceptance or saves-and-drops otherwise, then refreshes this receipt. If interrupted, inspect generation.rc, continuation.log, claim.rc and spark-relay/res/aframe148-1.{out,rc} before continuing. Do not repeat a claim or a completed load.
Background generation PID: 512875; continuation PID: 516274; upload-server PID: 516408.
Expected generation output: /workspaces/kprog-raw/aframe148/gen/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o; first-load output: /workspaces/kprog-raw/aframe148/result/. Generation has completed when generation.rc exists; expected first-load completion is within 15 minutes after relay dispatch.

Raw evidence: /workspaces/kprog-raw/aframe148/. The initial generation was stopped before a verdict to refine constant-zero recognition; its log is retained. Production source is committed in the task worktree; it reaches master only on a named-request gain.
