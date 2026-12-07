Production candidates (unlanded):
- f3082c3f45 Preserve base-relative intervals when materializing native stack addresses (inherited 548e2a8fd9 integrated with master SP protection).
- 57f9e77e53 Keep native return coordinate demand within bounded generation memory.
Counts: Tetragon 0/33 -> 0/33; Tracee 0/19 -> 0/19. New B verdict pending.
Measured cause: outer saved coordinate 758 survives B2533->B101948 at fp-176; B106904 loses SP=-184 through scalar-array offset72, selecting -168 and a wrong inner return slot (-112 rather than -128, expected coordinate2228). B101647 checks native return dispatch P0x45f/P0x507; observed path P0x507. Evidence committed in xframe189 receipt.
Tests: five coordinate fixtures, nine store cases, six copy-count tests, five LEA tests, one address-semantics test pass.
Running: pipeline PID1494395; generation PID1494396 (6GiB limit, CPUs8-19). Expected finish about 2026-12-07 12:07 UTC. Raw /workspaces/kprog-raw/xframe189/{generation.log,generation.exit,load.json,candidate-layout.json,bsame.log,verdicts/}. Driver compares 548e2a8fd9 B, skips same/retained/busy and above512 chains, and loads a changed B once via claim/add.
Exact next step: after pipeline exit read generation.exit and load.json; summarize the new log using vlog.py. Acceptance: wt.sh land xframe189 then record landed hashes and counts. Refusal: record first refusal/P mapping and preserve verdict. Chain>512: record frames unloaded and reduce layout. Worktree deadline2026-12-07T14:48:55Z. Reuse the pipeline verdict; if the driver stops before a first load, complete only the missing step under the existing claim protocol.
Blockers: generation running; no other blocker. Inherited worktree xframe187 saved and dropped.
