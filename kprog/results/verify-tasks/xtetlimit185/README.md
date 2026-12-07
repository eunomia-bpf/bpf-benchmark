# Callback context composition

The candidate composes the loop helper context with callback RSI and RBX, joins zero and repeated callback effects, and restores caller registers on return. Synthetic return edges stay outside native CALL/RET dispatch. Only effects projected into the original native frame reach lowering. The positive-count affine endpoint relation remains unfinished.

## Source and tests

Unlanded production commits:

```
9ab05a37fd Reapply saved cursor and count lowering candidate
59480a6835 Reapply native end-position factoring
660f9c6be3 Compose loop callback contexts and return memory effects
440501b4ad Project callback effects without specializing synthetic frames
f2bf3bb239 Keep callback-local storage outside native stack facts
85e0ff8bdd Limit callback summaries to resolved nonrecursive calls
```

The first two commits restore the predecessor prerequisites. The new callback summary resolves all eight previously absent requested source states. The ordinary stack extent is 280 bytes; the summary extent is 376 bytes. The callback count publication at P0x2b3f resolves to caller RSP+120. The position publications at P0x2bb9, P0x2c02 and P0x2c4d resolve to caller RSP+112. `alias-composition.json` records the instruction evidence. The summary-local frame is excluded from physical stack lowering.

Seven callback-context tests, four endpoint tests, 23 field-forwarding tests, 14 fixed-stack tests and five remaining-store tests pass (53 total). The rendered P0xccb endpoint still captures native cursor plus used; no constant capacity endpoint has been substituted.

## Verdicts and counts

The predecessor generation exited 0. Its load driver ran once and compared both representatives with retained outputs: post-13aOPX same/refused; post-1O5BCt same/refused. Zero new claims or loads. The predecessor worktree was saved and dropped at 2026-12-07T13:45:17Z; its commits and raw outputs remain retained.

Named Tetragon cohort: 0/14 before, 0/14 at handoff. Representatives: 0/2 before, 0/2 at handoff. No other application was generated or loaded. There is no new completed candidate verdict and no landing.

## Running step and continuation

Generation PID 1605994 started near 13:43:18 UTC. It runs one generation process at a time on CPUs 8-19 with the 6 GB limit applied to generation only. Inputs: `/workspaces/kprog-raw/xtetlimit185/pair-requests.tsv`. Outputs: `gen-projected/`, `generation-projected.log`, `generation-projected.exit` in the same raw directory. Expected completion near 14:05 UTC, including the generator's source-identity transition handling. Each final `gen.json` records its generating source and source-content history.

An earlier generation process group 1595268 was stopped before verdicts when source review separated summary-local frames from physical lowering. Its partial output and logs remain under `gen/` and `generation-interrupted.txt`. It has no claim or load.

When `generation-projected.exit` exists, run once:

```
python3 /workspaces/kprog-raw/xtetlimit185/load_once_projected.py < /dev/null
```

Use a detached logged job. The driver reads the printed bsame word against xtetlimit184, retains equal outputs, records frames and leaves rounded chains above 512 bytes unloaded, then claims each different eligible B. A reserved claim permits its first load; retained and busy claims stop. The guest load is outside the generation memory limit. Read `load-results.json` and summarize actual logs with the normal compact log summary.

If a representative gains, generate only the other twelve named requests still without retained acceptance, compare and load each changed eligible output once, then land on named gains. Otherwise continue from the candidate commits with a path-qualified affine relation linking published position to base+remaining across callback return and native loop joins. At the positive-count output predecessor derive endpoint=base+4096, then P0xccb=endpoint-kept. Native no-progress publications and flags retain their semantics.

The task worktree `/var/tmp/kprog-worktrees/kprog-xtetlimit185` is required by the running job. Complete the next step and land or save/drop before its three-hour TTL (created near 13:30 UTC; end before 16:30 UTC). No external blocker is recorded.
