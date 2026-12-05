# arm64 Tetragon partial-width recomputation

At source base fd524bf00a, the experimental packed candidate was restored from atetframe26/candidate-full.patch and extended with partial-width stack relations, constant rematerialization and register facts across control-flow joins. Volatile and escaping slots are excluded. Store removal uses conservative whole-cell liveness. This candidate is retained as scripts and was not landed.

| Request | Prior frame | Candidate frame | Reads replaced | Stores removed | Complete slots removed | Candidate instructions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| post-BZEDvA | 680 B | 680 B | 7,225 | 54 | 0 | 504,939 |
| post-JJoagQ | 680 B | 680 B | 8,059 | 47 | 0 | 503,860 |

Both candidates compiled with exit status 0. Each still needs a 704-byte rounded frame. Both differ from atetframe26's final retained candidate according to bsame.py; the comparison outputs are retained. No checker load was started because the frames exceed the 512-byte budget. Tetragon cohort acceptance remains 0/16. Other applications were outside this task.

Seven focused cases passed: partial copy, partial root clobber, wide read after partial write, constant partial read, volatile root, equal-register join, and unequal-register join. The tests are checks.json and check.py. Measurements are measurements.json, and full raw output is /workspaces/kprog-raw/atetframe27/measure/.

The measured remaining cause is that removing individual stores did not eliminate a complete stored cell, and frame allocation remained unchanged. Original instruction evidence at the prior live peaks B138986/B179530 remains in atetframe26/cause-evidence.json. The follow-up audit records unrecomputed reads for original MIR slots 459/460/461 and 454/455/456.

At approximately 16:59 UTC the Workspace command route returned a kubelet 502 followed by container-not-found failures. Access later recovered. The task worktree and compiler scratch were absent after recovery; the generation scripts, successful measurements and objects were retained on /workspaces. No production commit was created. The initial measure.rc=1 belongs to the failed first driver invocation; measure2.log and measurements.json retain the completed candidate run.

Restore by applying atetframe26/candidate-full.patch in a fresh coordinator-managed worktree, updating the worktree path in extend.py and running it. The script contains the complete replacement function. The original MIR inputs remain /workspaces/kprog-raw/atetframe26/mir/{BZEDvA,JJoagQ}.mir.gz. The original header change is part of candidate-full.patch. No freeze opening was added because this candidate did not lower the frames.
