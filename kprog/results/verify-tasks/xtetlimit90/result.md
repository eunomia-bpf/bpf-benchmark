xtetlimit90: completed verdict-and-cause step; no production landing.

Tetragon 0/14 -> 0/14; representatives 0/2 -> 0/2. Other applications unchanged, not regenerated or loaded.
Candidate a8ac3086ac: post-13aOPX refused, processed 16,777,217 / 16,777,216, first stop B28280, frame 496 bytes. post-1O5BCt retained the same indexed refusal; no additional load. This session made no loads/captures.
BTF preceding record B28266 maps to P0x1f53: mov rax, QWORD PTR [rsp+0x88], native cell -144 at RSP=-280. The stop extracts a packed saved-cell tag. Source analysis retains a mixed scalar/pointer tag (65), without the scalar-cell premise used at P0x210e. Instruction evidence and attribution limits are in the receipt.

Saved candidates:
a1a674910b Specialize proved four-lane native result stores.
a8ac3086ac Preserve proved scalar tags across full native stack restores.
Saved and dropped xtetlimit89; patches: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit89-20261206T093318Z/. Rebuildable scratch removed; raw objects/logs retained. No background jobs.

Exact next step: restore saved candidates through wt.sh in a fresh task; derive a sound mixed-cell representation change for P0x1f53/cell -144, preserve both pointer/scalar alternatives and all native bits, check equivalence, generate the two refused representatives, bsame-compare to xtetlimit89, claim and first-load only changed unindexed B. Land on named gains, then cover twelve remaining requests.
Blocker: the saved candidate still reaches the processing limit. Assigned step complete with measured instruction evidence.
Receipt: kprog/results/verify-tasks/xtetlimit90/README.md (commit reported by git).
