vfhist3 completed the historical 139-request status and current-source refresh step.
Production changes: none. Receipt commit: see /workspaces/kprog-raw/vfhist3/receipt-commit.log.
Named counts before -> after: Tracee 73/95 -> 75/95; Tetragon 18/38 -> 18/38; OTel 6/6 -> 6/6; total 97/139 -> 99/139.
All 139 retained lookups exit 0. Existing lines own 35 refused requests (xframe, copyhelper, xpair, xtable).
Seven current-source generations at landed 510756d57cf59c7c233ff8c5b061027e0e746808 succeeded. Four B compare same and kept their refusals with zero loads. Three changed B were each claimed, loaded once and indexed.
post-MbcWYu and post-xphN8u accepted; these historical requests are absent from the latest complete census verdict table, so aggregate census denominators were not changed.
post-x5cCW4 refused: B2, processed 3, fp-520 write before native P; direct main/helper frames 576/16 bytes, checker early stack=480+0. Current source/tool commit 510756d57c.
Four unchanged negative-length native paths remain refused: post-2kO4j3 P0x1727, post-BGAWas P0xf8c, post-ZnDwkv P0x146c, post-ymB6y0 P0x1111.
Next: assign post-x5cCW4 a focused frame-reduction task using /workspaces/kprog-raw/vfhist3/gen/x86_kvm_corpus_20261201_143829_608812-post-x5cCW4/trusted_x86.bpf.o and frame-evidence.json; reduce the generated prologue/storage while preserving P, compare changed B and load once. Existing 35 requests continue with their listed owners.
Supplied coordinator aggregate x86 299/385 and arm64 264/349 remains separate; no census run.
No background jobs or pending claims. Worktree vfhist3 saved/dropped at 2026-12-07T01:04:03Z. Blocker for post-x5cCW4: generated stack frame exceeds 512 bytes.
