Source-region boundary storage candidate, 2026-12-07.

Candidate 58def06f07 materializes non-address-exposed values in region-local storage, writes values back through ordinary C cleanup at every exit, and reconstructs the two fixed register alias tables inside each region from canonical register objects. Address-exposed storage retains its identity. It recovers 2fe955e751 on current master through a three-way patch. Candidate ee1703e574 adds a private array and register-object identity to the partition fixture. These commits are unlanded.

Both local fixture runs match 4096 executions, including backward edges, early returns, nested cleanup, canonical aliases and private array state. BTF, one entry and one stack map are retained. The production change follows design.md specialization step 2, “simulator 在编译期针对这份数据做特化”.

Generation uses three workers on CPUs 8-19, each with a 6291456 KiB virtual-memory limit. Four named requests are scheduled. generation-progress.json is a timestamped resource snapshot; final peak RSS and entry frames are written by analyze.py after generation. Region zero has 37 private values and 66 canonical captures for post-fSeJSO; post-3JT6pR and post-7d0EC6 have 48 private values and 67 canonical captures. Both fixed alias tables are reconstructed. Optimized post-fSeJSO region zero still contains boundary copies of 216, 512 and 88 bytes in each direction; region0-storage.json retains this intermediate evidence. This is not a stock-checker verdict.

The detached pipeline runs analyze.py, compares completed B with the latest retained objects using bsame.py, queries and claims the shared verdict index, packages newly reserved keys, and submits first loads to Spark guests with 16 GiB RAM. The load memory limit is independent of generation. The collector retains guest identity, adds each first verdict to the index, and summarizes logs with vlog.py. Claims with retained or busy results and unchanged objects receive no new load.

Counts at receipt: named Tetragon 0/4; Tetragon cohort 0/17; Tracee cohort 1/6; supplied arm64 census 264/349. No completed candidate B verdict is available at this receipt. All previous verdicts remain with their original B and commits.

Raw output and live job state: /workspaces/kprog-raw/arange162/. See result.md for PIDs, worktree deadline and the precise continuation. Landing depends on a gain in the named requests. The worktree remains available to the running generators and packaging step.
