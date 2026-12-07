atetframe249: frame reconstruction with retained roots.

Candidate 709467440698d98b659a0ea7a7a99b5be9b5f751: restore saved 38be865a05 and dependencies; keep candidate root cells while applying independent leaf reconstructions. Design basis: kprog/docs/design.md validation step 2 specializes the faithful ISA interpreter to P and compiles B before ordinary static checking. Twenty-nine focused tests pass: 17 frame/value and 12 provenance tests.

Predecessor at 38be865a05: post-BZEDvA refused at B19, invalid write R10 off=-520 size=8; processed 18 instructions. Frame 584 B; 240901 instructions. The predecessor verdict remains indexed. Physical spill evidence: 584 live bytes at block 4324, including 40 B permanently live address-taken storage and 544 B direct cells; packed arena 584 B. The peak has 70 regions: one 32 B region and 69 regions of 8 B. Source instruction evidence includes the stack.67 reload at debug-location !465323, followed by the 32-bit comparison at !465325.

Candidate frame 584 B; instructions 240901; new verdicts []; state saved-and-dropped; error none. Comparisons and verification-source commit are in candidate-comparisons.json. Retained or busy claims stop before a load.
Named counts before -> after: Tetragon 0/1 -> 0/1. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain the coordinator census.

Exact next step: Restore 709467440698d98b659a0ea7a7a99b5be9b5f751 through wt.sh. Use peak-component-evidence.json and peak-instruction-evidence.json to reduce simultaneous live values at physical block 4324. Preserve address-taken storage and retained tag dependencies. The measured 584 B live set equals the packed frame, so address its 544 B direct live cells rather than arena placement. For a new B refused at the processing limit, take its single whole-run direct-observer capture and record the three largest regions before editing their instructions.
Blockers: named frame and checker verdict recorded
Raw output: /workspaces/kprog-raw/atetframe249. Generation PID 965801; completion PID 967893. Expected generation 2-10 minutes; Spark load 5-15 minutes after transfer when B differs. Expected files: generate.rc, frame-evidence.json, candidate-comparisons.json, load-results.json when a new load is reserved, complete.json. Guest 16 GiB; generation process only 6 GiB. The relay uses the current pod address on port 20249.
