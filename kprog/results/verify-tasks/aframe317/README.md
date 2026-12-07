aframe317: independent packed-stack-tag candidate 30c834c27816b3b5c182dde2153d78733fdfe781; generation and follow-through running.

Retained B at 44205744ae: refused at B21960 / P+0xcb0, processed 5,057, frames 472/16 B, rounded chain 512 B.
Retained B at ba172398b5: refused at B98937 / P+0x1430, processed 9,229, frames 480/16 B, rounded chain 512 B. This verdict is retained without another claim or load.

Instruction evidence: the latter map key is loaded from fp-184 at B98935. B27884 stored a scalar there. On that path B29056 loaded .bss.kprog_stack+32, after the packed stack-tag nibble was widened to 0..15. The native slot-32 reload at P+0xf9c supplies X19; P+0x142c copies X19 into the key argument for P+0x1430. BTF maps the delayed scalar spill to P+0xfa0.

Candidate production: 57bef46784 expresses scalar-tag invalidation independently per nibble, preserving pointer tags, native values, helper effects and flags. Fixture commit 30c834c278 compares 4,096 adjacent-tag combinations over all 16 lanes with the preceding packed arithmetic expression; all agree. Four helper provenance fixtures pass.
Restored dependencies in this task worktree: cf9eaf681c (constant captures), 700c5ec09c (residual source projection), d7d42e6252 (surviving origins within blocks). These restore the ba172398b5 candidate onto current master; none has landed from this task.

Counts before -> after: Tracee 140/169 -> 140/169; arm64 275/349 -> 275/349; post-HZ4h1r 0/1 -> 0/1. No new verdict yet.

Running: driver PID 1727973, generation shell PID 1727974. Expected completion about 2026-12-07 16:10 UTC. Raw logs and outputs: /workspaces/kprog-raw/aframe317/. Worktree: /var/tmp/kprog-worktrees/kprog-aframe317. The driver automatically measures frames, compares against aframe315 B with bsame.py, claims only a changed B within the 512-byte chain, dispatches one Spark stock-checker load, indexes its verdict, summarizes it, maps a refusal and lands on acceptance or saves/drops otherwise; it then commits the final receipt.

Exact next step: read completion.json and followthrough.done when present. If the driver has exited without them, read driver.log and followthrough-error.txt and finish only the missing step. Keep any retained indexed verdict; do not repeat a claim or load. When frames exceed 512 B, compare new frame objects with the ba172398b5 480/16-byte frames and keep B unloaded. The next compiler change after a refusal follows its first instruction mapping in refusal-mapping.json.
