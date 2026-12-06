xtetlimit126: backend frame cause measured, no landing.

Commits (saved candidate, not landed):
1e7042d982 Retain the fixed-frame and Boolean lowering candidate for slot diagnosis.
67e1fea563 Retain the saved candidate shaping dependencies for slot diagnosis.
7d9ca41471 Retain the saved candidate stack and loop storage definitions.

Counts: Tetragon 0/14 -> 0/14 retained landed acceptances; other applications unchanged. Zero claims and zero checker loads. xtetlimit125 completed: both representatives 520 bytes and 66,627 instruction slots, both different from xtetlimit124. Diagnostic post-13aOPX at 7d9ca41471 is equivalent to retained 48d870f091 and still 520 bytes; no reload.

Measured cause: emitted fp-520 object 64 is packed slot 216 and greedy spill 247, matched by object order and per-block store order. Its 41 stores/three reloads carry a umin.i32 scalar (%30002/%30003/%30004), the bb.10891 slot-252 copy/shift/add chain, and generic-read scalar values at P0x216d (%44802/%44832/%45111/%45113/%45114). It is not the preceding scalar CMOV32 result. Reaching-definition counts at reloads bb.10864, bb.16315 and bb.16316 are 1, 37 and 4. Fp-512 object 63 is the packed 215/217 pair (greedy 235/273), with 15/1 and 8/2 stores/reloads; both have nonzero incoming values. Full expressions and instruction evidence are in kprog/results/verify-tasks/xtetlimit126/.

Exact next step: restore the complete candidate through 7d9ca41471 in a fresh task worktree; shorten or reconstruct the measured greedy-247 lifetimes and slot-252 expression at P0x216d, retaining scalar and map-value cases. Check all definitions before changing a whole colored cell. Regenerate both representatives after that actual lowering change, bsame against xtetlimit125, and load only changed objects at most 512 bytes under the vindex claim protocol. Named gain triggers the other twelve and landing.

Blocker: 520-byte frame. All jobs have ended. Worktree saved/dropped at /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit126-20261206T190729Z/. Raw logs and objects remain under /workspaces/kprog-raw/xtetlimit126/. Compiler intermediates removed after evidence extraction. No performance, image or kernel build ran.
