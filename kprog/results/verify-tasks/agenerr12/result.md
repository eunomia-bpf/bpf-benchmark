# Result

Production candidate `11e62fa2f2bdc0970e9124dbda028468624939c9` is committed and unlanded in `/var/tmp/kprog-worktrees/kprog-agenerr12`. Tracee named cohort: retained accepted 0/3 -> 0/3, refused 3/3 -> 3/3; candidate verdicts pending 0/3. Source-state evidence and the proposed scalar-read subprogram are recorded in README.md and source-state-evidence.json.

Generation PID 690968, driver 690970, workers 691049/691050/691051; estimated finish 2026-12-05 09:42 UTC. Expected completion marker: `/workspaces/kprog-raw/agenerr12/generate.done`; log: `generate.log`; outputs: `candidate/<request>/gen.json` and `trusted_arm64.bpf.o`. `state.json` records the observation. No guest load is running and no verdict-index claim was made.

Exact next step: inspect generate.done and the three gen.json files. From the Workspace run `python3 /workspaces/kprog-raw/agenerr12/driver.py` to compare each generated B with the latest retained B using bsame.py, obtain the shared verdict-index claim, and package first loads. The prepared driver uses the task worktree's verify_guest.py and the preserved request contexts. It records comparisons/claims in records.json and packages in jobs.json. Correct generation errors before claiming or loading.

For pending first loads use the existing arm64 Spark guest path: start the prepared server.py on port 19399, deliver load.py to spark1 and spark2 through Windows OpenSSH, and run each worker with its host number. load.py uses fresh agenerr12 output directories and the existing image hash. After results arrive run `python3 /workspaces/kprog-raw/agenerr12/driver.py --collect` to validate hashes and add each first verdict to the shared index. Run guest loads outside the generation memory limit. Reused verdicts receive no load.

If the named requests gain, update this receipt and land with `wt.sh land agenerr12`. Otherwise preserve the new first-refusal instruction evidence and continue the same problem, or save/drop the worktree before its three-hour TTL. Keep the task worktree while generation reads it. Pending generation is the current dependency boundary; checker acceptance and the state-convergence effect remain unmeasured.
