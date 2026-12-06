Completed the diagnostic stopping condition: one rotating capture of retained 3JT6pR B at 77d98816de on Spark1, 16 GiB guest. Object/Image/verify-b hashes match the retained run; indexed refusals remain unchanged. No new ordinary load or generation.

Captured 814,766 visits, 2,435 distinct instructions; B161498–B161680 has 75,717 visits. B161639 has 1,559 visits with both operand intervals 0…0xffffffff. Tail source loads P0xbe8/P0xbf8/P0xc08 have 31,605 / 66,345 / 179,390 visits. All twelve region BTF records match reconstructed source. Full evidence is in kprog/results/verify-tasks/arange106/ and /workspaces/kprog-raw/arange106/analysis-summary.json.

Counts before -> after: Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6. Representatives 0/2. The nineteen others stay ungenerated. No production change landed. Saved stack 5ece513489 + 77d98816de is preserved at /workspaces/kprog-raw/worktrees-saved/kprog-arange106-20261206T024134Z; task worktree removed.

Exact next step: restore that stack in a fresh task worktree and factor repeated tail-load source/address selection at P0xbe8/P0xbf8/P0xc08, preserving per-load faults, register/tag writes, helpers and memory effects. Regenerate only 3JT6pR and 7d0EC6; bsame against arange104; claim then load each reserved changed B once. Land on named-request gain, then generate the nineteen others.

Predecessor server PID 349483 and new server PID 357146 stopped. Spark worker PID 1818168 completed capture/upload. No pending jobs. Blockers: none. No timing or paper work.
