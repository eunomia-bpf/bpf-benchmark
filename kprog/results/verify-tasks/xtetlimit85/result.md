xtetlimit85: predecessor verdicts and instruction mapping complete; no gain, no landing.

Unlanded candidates saved:
- f4574e23cce7f3875f792e8ba0993d5dd27901d4 Factor bounded cursor advances without narrowing native comparisons.
- b1449f073eb3d53a8a42f31df65578913d72d3d6 Account for direct native call entries in affine loop proof.

Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14. Representatives 0/2 -> 0/2 accepted. Other applications retain their counts. Both B differ from xtetlimit81. post-13aOPX was refused at B30808 after 16,777,217 processed instructions (limit 16,777,216), frame496. post-1O5BCt reused the indexed refusal (claim exit0 retained). This session performed zero generations/claims/loads.

B30808 r2+=280 belongs to BTF source line15533, native P0x1efd mov r15,[rsp+0x10], following lookup P0x1ef5. Exact unique target source match from in-memory rendering of the retained proof. The stop records global processing-limit exhaustion; the retained tail does not locate the dominant state-growth instruction.

wt.sh drop xtetlimit84 saved commits/patch under /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit84-20261206T084454Z and removed the worktree. No new production change. Evidence receipt: kprog/results/verify-tasks/xtetlimit85/README.md. No running jobs or environmental blockers.

Exact next step: analyze retained candidate B plus P0x1cf5–P0x20fb CFG for predicates carried through the map-lookup comparison chain; establish state-growth location before choosing the next lowering. Restore saved candidates in a fresh task worktree when implementing; retain full comparisons and frame<=512. Never repeat the indexed acceptance/refusal load.
