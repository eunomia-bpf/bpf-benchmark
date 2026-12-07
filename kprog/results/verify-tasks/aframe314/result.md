aframe314: residual source-origin selection implemented; generation and first-verdict follow-through running.

Production candidate 3e946a7aa316ed364645a51140faee7b535a9c32; restored predecessor content at a05651f40d from ed7bcfe68b. Both commits are in the task worktree and remain unlanded.

Measured cause: the same source origin occurs at three block entries. The previous selector stopped at the first entry. B at 44205744ae selected the final residual store projection by its block name, with frames 472/16 B (rounded chain 512 B). The candidate now selects the final matching projection independently of generated block names. Native operations, memory effects and BTF prototypes are preserved. The repeated-origin fixture passed for repeated matches, renamed blocks, shallow debug chains and absent origins.

B at ed7bcfe68b has frames 696/48 B (rounded chain 768 B) and stayed unloaded. Relative to 44205744ae, entry allocation/spill bytes are 423/268 versus 326/144 (+97/+124); helper allocation/spill bytes are 8/36 versus 0/16 (+8/+20). A 128-byte aggregate capture remains in that B. First frame access beyond 512 B is B1790 at fp-520, mapped to P+0x78, source line 799. Object offsets, spill signatures and instruction locations are retained in the attached JSON records.

Retained verdict: B at 44205744ae refused at B21960 / P+0xcb0 after 5,057 processed instructions. That B keeps its verdict.

Counts before -> after: Tracee 140/169 -> 140/169; arm64 274/349 -> 274/349; post-HZ4h1r 0/1 -> 0/1. Candidate generation is pending; other applications keep their receipts.

Driver PID 1653671; generation PID 1653673 (child specialization PID 1653719). Log /workspaces/kprog-raw/aframe314/driver.log. Generation started about 14:39Z; expected generation completion about 14:58Z on 2026-12-07, then relay load if eligible. Worktree /var/tmp/kprog-worktrees/kprog-aframe314. Raw output /workspaces/kprog-raw/aframe314/.

Exact next step: read completion.json and followthrough.done once. The detached driver generates only post-HZ4h1r, records frames, compares with 44205744ae using bsame.py, claims the B, and loads a changed B once only if its rounded chain is at most 512 B. Claim retained/busy results skip loading. It records the first refusal and P mapping, lands on acceptance, otherwise saves and drops the candidate, then commits the final receipt. Do not regenerate or reload completed work. If the driver stops before completion, finish only its missing step. No session waits for this job.

Blockers: no external blocker; the new frame measurement and verdict are pending.
