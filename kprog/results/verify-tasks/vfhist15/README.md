vfhist15: implemented per-value-web tag spill widening; generation and its single-load driver are running.

Saved production candidates in the task worktree (not landed):
- 56f5d6131e — Place disjoint helper cells in packed frame tail padding (restores 6af2ef55b4).
- 745ce66608 — Rematerialize exact 32-bit private spill constants (restores cead643096).
- 7780f393eb — Carry exact word spill recipes across predecessor blocks (restores 36c3756a89).
- d894bc463d — Preserve path values in zero-extended private tag spills.
- 8d0abd1aac — Widen proven tag value webs before frame placement (current source).

The current implementation follows kprog/docs/design.md step 2: specialize the faithful interpreter into B for ordinary stock checking. It selects a connected group of direct nonvolatile word accesses, follows register definitions across predecessors and copies, and checks recursive reloads within that same group. Only mixed nonnegative byte constants qualify. Their sources are zero-extended; full-width stores and loads preserve their distinct values. The widened eight-byte live ranges enter byte-interference placement. A placement that does not reduce storage returns the original document.

Retained instruction evidence places the tag in a reused slot 534 with both word and full-width groups. The first prototype selected entire four-byte slots; its generation was stopped before a generated verdict so the current implementation could select value groups instead. Both attempt logs remain in raw output. There was no claim or load for that first attempt.

Focused validation: 8 prior word-recipe cases, 8 tag-source cases, and 8 differential path/input executions passed. Differential inputs include live 64-bit values 0, 1, 0xffffffff and 0xffffffffffffffff on both tag branches. The comparison observes every modeled live register. Frame and native-program checker results remain pending.

Counts before -> after (retained totals; no new verdict or census refresh yet):
- Named Tracee post-x5cCW4: 0/1 -> 0/1.
- Tracee: 75/95 -> 75/95; Tetragon: 18/38 -> 18/38.
- OTel: 6/6 -> 6/6; total: 99/139 -> 99/139.

Background driver PID/PGID 1107242; generation PID 1107243. Started at about 04:18 UTC, expected to complete generation and its comparison/index/load sequence around 04:23-04:28 UTC. Logs: /workspaces/kprog-raw/vfhist15/driver.log and generate.log. Completion: /workspaces/kprog-raw/vfhist15/candidate-completion.json. The driver compares against retained B at 36c3756a89 with bsame.py, uses vindex claim, loads only on exit 1, and adds the resulting verdict. Guest loads are outside the generation-only 6 GB limit.

Exact next step: read candidate-completion.json and summarize the generated frame-choice and packed-lowering metadata. If a new B was loaded, read candidate-vlog.txt for verdict, processed count and first instruction, then extract only the instruction evidence needed for its cause. On a named acceptance, land vfhist15 with wt.sh land and record the landed commit; otherwise retain the indexed verdict and save/drop the worktree with wt.sh drop after preserving metadata. Commit the completed receipt with csub/commit.sh. No regeneration or reload of this candidate is needed. The worktree /var/tmp/kprog-worktrees/kprog-vfhist15 was created around 04:11 UTC and must be landed or dropped before 07:11 UTC (preferably before 06:41 UTC). Compiler scratch remains under /var/tmp/kprog-tmp/vfhist15 until analysis ends. No external blocker; only this running generation/load sequence remains.
