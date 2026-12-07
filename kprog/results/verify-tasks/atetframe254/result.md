atetframe254: physical frame-root propagation through loop joins.

Production candidate 4778e5856e60d204b7dc10378210895057f62e27: restore cb25c17931 dependencies with current x86 lowering. Replace the bounded backwards root search with physical-register fixed-point propagation. Joins require equal reaching expressions; unknown paths, changed loop backedges, root overwrites and observable storage keep their original values. Design basis: kprog/docs/design.md specializes the faithful ISA interpreter to the target program for ordinary abstract interpretation. Thirty-nine focused tests pass, including unchanged loops, changing backedges, unknown paths and storage lifetimes.

Predecessor complete.json was read once: saved-and-dropped. At cb25c17931, post-BZEDvA refused at B19, processed 18, frame 584 B. Retained physical peak is block 4324, 544 B direct cells plus 40 B address-taken storage. Cells 54-64 include offsets derived from registers across loop joins; instruction definitions and per-cell trace evidence remain in raw output.

Generated candidate frame pending B; instructions pending; new verdicts []; state generation-running; error none. Comparison records source and verification-source commits. Same, retained and busy keys stop before a load.
Named counts before -> after: Tetragon 0/1 -> 0/1. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain the coordinator census.

Exact next step: Read complete.json after the completion PID exits. The pipeline measures B, compares with retained atetframe252 B using bsame.py, loads a reserved changed B once on a 16 GiB Spark guest, and lands a gain or saves and drops the candidate.
Blockers: changed-B generation and first verdict pending
Generation PID 1021736; completion PID 1021737. Expected generation 2-10 minutes; Spark load 5-15 minutes after transfer for a different B. Outputs: /workspaces/kprog-raw/atetframe254/generate.rc, frame-evidence.json, candidate-comparisons.json, load-results.json when reserved, complete.json. Transfer address 10.42.1.20, port 20254. Generation alone has a 6 GiB limit; the guest has 16 GiB. Measurement PID 1021735 writes fixed-point-frame-evidence.json and fixed-point-reconstruction.json.
