agenerr172: completed candidate verdict and native field provenance

Production commits: none. Candidate 336c922b4a stays refused and unlanded; no claims, regeneration or loads were repeated.
Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.
336c922b4a B: processed 16777217; total_states 1449016; peak_states 40490; max_states_per_insn 88; final B66634 in shared helper, caller B35249/P0x39d8; checker stack 384+0, rounded static sum 416 B. Earlier e26e213a21 B retains its refused verdict at B53595/P0x4850, total_states 1444590, peak_states 44618.

Eight fields traced: fp-8 is the generated iterator; fp-192 is scratch rewritten through the byte-load helper before its byte read. The other six map to x10, x9, x13, w22, x12 and x8. Each has an explicit native read before replacement on at least one exit path; no whole native value may be cleared unconditionally at these heads. Evidence: kprog/results/verify-tasks/agenerr172/{README.md,native-field-paths.json,field-bytecode-evidence.json,verdict-evidence.json}.

NEXT: restore saved candidates 9e5c64509c, c5afd4e876, bcbd098b4b, 4156887568, 336c922b4a into the next task worktree; prove the w22 invariant from native reaching definitions and guards at P0x441c/P0x4654/P0x488c, including modular subtraction, then preserve any proven interval in lowering. Resolve generated scratch indirect-write liveness separately. Generate only post-xKDiTz and compare with the latest retained B; load a changed B once via vindex if rounded frames <=512 B. Keep semantics and NZCV.
Blocker: no landed acceptance, and no tighter native w22 bound was proved in this step.
Jobs: none. All predecessor PIDs named in the prompt have exited; no server needed stopping.
