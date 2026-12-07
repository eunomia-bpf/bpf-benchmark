atetframe254: physical frame-root propagation through loop joins.

Production candidate 4778e5856e60d204b7dc10378210895057f62e27: restore cb25c17931 dependencies with current x86 lowering. Replace the bounded backwards root search with physical-register fixed-point propagation. Joins require equal reaching expressions; unknown paths, changed loop backedges, root overwrites and observable storage keep their original values. Design basis: kprog/docs/design.md specializes the faithful ISA interpreter to the target program for ordinary abstract interpretation. Thirty-nine focused tests pass, including unchanged loops, changing backedges, unknown paths and storage lifetimes.

Predecessor complete.json was read once: saved-and-dropped. At cb25c17931, post-BZEDvA refused at B19, processed 18, frame 584 B. Retained physical peak is block 4324, 544 B direct cells plus 40 B address-taken storage. Cells 54-64 include offsets derived from registers across loop joins; instruction definitions and per-cell trace evidence remain in raw output.

Generated candidate frame 472 B; instructions 245045; new verdicts ['refused']; state saved-and-dropped; error none. Comparison records source and verification-source commits. Same, retained and busy keys stop before a load.
Named counts before -> after: Tetragon 0/1 -> 0/1. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain the coordinator census.

Exact next step: Inspect fixed-point-reconstruction.json and fixed-point-frame-evidence.json together with candidate frame evidence. Continue on remaining direct cells 54-64 using their unchanged stored roots; preserve address-taken cells and root lifetimes. Generate only post-BZEDvA, compare against this retained B, and load a newly reserved changed B once.
Blockers: see measured frame and indexed verdict; requested direct-cell reduction remains unless accepted
Generation PID 1021736; completion PID 1025200. Expected generation 2-10 minutes; Spark load 5-15 minutes after transfer for a different B. Outputs: /workspaces/kprog-raw/atetframe254/generate.rc, frame-evidence.json, candidate-comparisons.json, load-results.json when reserved, complete.json. Transfer address 10.42.1.20, port 20254. Generation alone has a 6 GiB limit; the guest has 16 GiB. Measurement PID 1021735 writes fixed-point-frame-evidence.json and fixed-point-reconstruction.json.
