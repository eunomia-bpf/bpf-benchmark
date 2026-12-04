# x86 default compilation and first stock-checker verdicts

Four named pilots were generated at source commit 5906dd48b0 from the xspill worktree with the existing B compilation pipeline. The default B had direct frame-access depths of 848 bytes (post-EFJCpH), 1312 (post-Gx6qG2), 1000 (post-MtIuQx) and 1016 (post-cFmuAG).

Each B was compared with its retained object using bsame.py and queried against the shared verdict index. All four were new B/context keys. Each received one stock-checker load in one x86 guest, and each result was added to the shared index. The actual verification commit and source hash are in x86-verify-identity.json. The B hashes, generation records, request contexts and first-refusal register/branch excerpts are retained here. Original B and proof objects remain under /workspaces/kprog-raw/xspill/default-x86/.

| request | verdict | first refusal | processed |
| --- | --- | --- | ---: |
| post-EFJCpH | refused | B1, fp-656, size 8 | 2 |
| post-Gx6qG2 | refused | B7, fp-520, size 8 | 8 |
| post-MtIuQx | refused | B1, fp-968, size 8 | 2 |
| post-cFmuAG | refused | B1, fp-976, size 8 | 2 |

The four new B have 0 accepted and 4 refused. The earlier accepted post-Gx6qG2 B and verdict remain retained in their own record and in the linked historical receipt. No production change has landed. Retained acceptance counts are unchanged: Tetragon 1/3 named requests and Tracee 0/2. The fifth Tetragon request, post-JnVyYp, is still in the default MIR storage pass at this snapshot and has no new verdict.

The post-JnVyYp input MIR contains 48 default objects totalling 384 bytes and 1653 spill objects totalling 7416 bytes before the existing x86 packing pass. Its observed MIR has 214 lifetime-start and 214 lifetime-end lines. These counts describe the retained MIR input, not an allocated frame size or a completed compiler verdict.

The compiler-option comparison and selected-B generation remain active under /workspaces/kprog-raw/xspill/. The root xspill result.md records their state at the end of the session. The source P, kernel and checker are unchanged. No timing run occurred.
