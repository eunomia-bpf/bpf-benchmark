Candidate commits, unlanded:
3e64886da9 Preserve native copy count bits across explicit predecessor edges (restore d3bceab95d chain).
f93ad58511 Keep native fill counts invariant across numeric iterator visits (production36 lines, freeze2, test58).
Counts: Tetragon named0/33→0/33; Tracee named0/19→0/19; candidate verdict pending.
Capture completed exit0/analyze0: d3bceab95d still refused B39097/P0x8b4, processed16777217, frame480+0. No additional diagnostic or retained-B load.
Measured cause: P0x13ac scalar fill count enumerates229..255; its count persists in four scalar spills and a base-plus-count pointer through P0x1446. Actual captured cycle heads: B31894/P0x1446,197 visits; B31573/P0x13ac,27. B39350/P0x8d5 is a return join,4302 visits. Only two true cycle heads appear in the retained slice.
Changed the fill arm to exact numeric-iterator byte positions with invariant full64-bit count, chunked within signed iterator range; same byte values/order, zero fill, flags, clobbers and nativeP0x3e7. Focused native/bytecode host test passed lengths0..4096 and four chunk-boundary lengths.
Pipeline PID1584159, generation PID1584161, started13:24:40Z; expected outputs around13:45Z. Generation under6GiB, guest outside that limit. Driver compares xframe191 retained B using bsame printed word, records over512B chains unloaded, claims once and loads changed B once only on reserved1, then indexes its verdict.
Worktree remains /var/tmp/kprog-worktrees/kprog-xframe193 for generation, created~13:14Z, TTL~16:14Z. Scratch /var/tmp/kprog-tmp/xframe193; evidence /workspaces/kprog-raw/xframe193.
Exact next step: when pipeline exits, read generation.exit and load.exit/load.json, summarize verdict once with vlog.py; wt.sh land xframe193 on named acceptance gain, otherwise wt.sh drop xframe193 retaining candidate commits and verdict evidence. Complete and commit the receipt, then remove scratch. No other requests or repeated B loads.
Receipt kprog/results/verify-tasks/xframe193/README.md with capture/state/CFG evidence, test log and exact generation/load drivers.
Blocker: generation and first changed-B load running; no result claimed for the candidate.
