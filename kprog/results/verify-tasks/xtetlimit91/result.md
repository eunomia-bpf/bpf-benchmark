xtetlimit91: mixed-cell representation step completed; new processing-limit stop measured; no production landing.

Candidate commits:
a4de5eb7dc Specialize proved four-lane native result stores (restores a1a674910b).
95da07d26e Preserve proved scalar tags across full native stack restores (restores a8ac3086ac).
441d4facc1 Separate pointer and scalar alternatives in a mixed saved cell (84 added / 8 removed lines, including 2 freeze rows).
f61df0da2a Bind the numeric saved-cell arm in inline handlers (9 added / 3 removed lines, including 1 freeze row).
Receipt 38ba6ef8dd records implementation and the in-flight handoff; the completed verdict receipt follows it.

Tetragon 0/14 -> 0/14; representatives 0/2 -> 0/2. Other applications unchanged, not regenerated or loaded. The remaining twelve requests retain their prior verdicts.
Source selection chooses saved word 17 / cell -144 at P0x1f53. Paired storage retains the existing discriminator, both alternatives and all native bits. Equivalence passed 9,487 cases, with seven changed-premise rejections. First generation at 441d4facc1 recorded two inline-binding compile errors; f61df0da2a fixes them and generated both representatives.
Both new B differ from xtetlimit89 according to bsame. post-13aOPX received one first indexed load and was refused after 16,777,217 / 16,777,216 processed, first stop B37739, frame 504 B. post-1O5BCt reused that indexed refusal with zero additional loads. Verify launcher commit f61df0da2a; verify-identity.json retains the guest checker identity.
BTF maps preceding B37735 / generated line 16993 to P0x21c3: mov QWORD PTR [rsp+0x40], 0. RSP=-280 makes cell -216, saved word 8. B37735 loads fp-16, B37736/37737 load 0xfffffff0ffffffff, B37738 clears nibble 8, and B37739 writes the packed metadata word. 2,698 generated-source BTF records aligned. The measured stop is packed-tag invalidation; no per-instruction state histogram was captured.

Candidates saved and worktree removed at 09:51Z: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit91-20261206T095105Z/. Raw objects/logs: /workspaces/kprog-raw/xtetlimit91/. All jobs finished; no background PIDs. Rebuildable scratch removed.
Exact next step: restore the four saved candidates in a fresh authorized task worktree. Derive equivalent metadata publication for full-width zero stores P0x21ba/cell -208 and P0x21c3/cell -216, folding transient erase-then-save tag work while retaining the native writes, both alternatives, final tags and frame lifetime. Check equivalence and changed premises; generate only post-13aOPX and post-1O5BCt; compare against the retained xtetlimit91 B; claim and first-load only changed unindexed B. Land on named gains, then cover the remaining twelve still-refused requests.
Blocker: candidate f61df0da2a remains at the processing limit at B37739/P0x21c3. This task ends with measured instruction evidence.
