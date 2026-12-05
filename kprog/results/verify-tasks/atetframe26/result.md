# Exact continuation

Measured cause recorded; no production change landed. Tetragon named cohort acceptance remains 0/16. Both local candidates retain 680-byte frames (704 rounded), with zero stored cells removed.

Start from packed candidate b5c33d8399 and these files:
- kprog/results/verify-tasks/atetframe26/cause-evidence.json: each largest root/copy group live at B138986/B179530, with original MIR cells and rejecting access patterns.
- mir-audit.json and access-audit.json: partial access exclusions and unmatched full-width reads at explicit machine blocks.
- candidate-full.patch: width-aware, named-reference, per-read experiment; baseline.json and candidate-measurements.json give its provenance and measurements.
- /workspaces/kprog-raw/atetframe26/mir/{BZEDvA,JJoagQ}.mir.gz: retained before-prologepilog inputs. Extract into the next task scratch directory.
- /workspaces/kprog-raw/atetframe26/prepare_candidate.py and measure_final.py: measurement driver; update their worktree paths for a new task.

Next compiler step: extend the proven relation analysis to partial-width reads while preserving their zero-extension and partial-write semantics, and retain the dataflow facts needed for the unmatched reads at joins. Begin with BZEDvA cells 459/460/461 and JJoagQ cells 454/455/456 from cause-evidence.json. Measure whether a whole stored cell can actually be removed; the full-width-only substitution already measured here removed none. Keep only frame-lowering changes, regenerate with the new task worktree's gen.py, compare B with bsame.py, and load changed B once only when its rounded chain fits 512 bytes. Land on representative gains before covering the other fourteen requests.

All generation, compilation, frame mapping and diagnostic jobs finished with no background PID pending. No expected finish time remains.
