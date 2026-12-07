atetframe252: private frame initializer motion and peak evidence.

Production candidate cb25c17931e414a89083ecbcfb1cd96232ea5eff: retain saved 7094674406 dependencies while preserving current x86 lowering; move sixteen nonvolatile private entry constants along access-free paths to first loads or mixed-path merges. Later writes, tag loads, indirect destinations and address-taken storage remain. Design basis: kprog/docs/design.md specializes the faithful ISA interpreter to the target program for ordinary abstract interpretation. Thirty-five focused tests pass, including dynamic/zero merges, loop entries, overwrites and address-taken storage.

Predecessor complete.json was read once: saved-and-dropped, B unchanged. Retained at 38be865a05: post-BZEDvA refused at B19, processed 18. Physical peak at block 4324: 584 B total, 40 B address-taken and 544 B direct cells. Moving sixteen initializers preserves that measured 584 B peak. Constants must meet previously accessed paths at early merge boundaries, including blocks 2 and 10. Peak regions, moved initializer sites and first definitions for 32 scalar cells are retained as instruction evidence. The requested 72 B direct-cell reduction has not been achieved.

Generated candidate frame pending B; instructions pending; new verdicts []; state generation-running; error none. Candidate comparisons record the generation source and verification-source commits. Retained and busy claims stop before a load.
Named counts before -> after: Tetragon 0/1 -> 0/1. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain the coordinator census.

Exact next step: Read complete.json after completion PID exits. It measures generated B, compares with retained atetframe249 using bsame.py, reuses same or retained B, loads only a reserved different B once on a 16 GiB Spark guest, and lands an acceptance or saves and drops the candidate.
Blockers: generation and first changed-B verdict pending
Generation PID 994438; completion PID 995469. Expected generation 2-10 minutes; Spark load 5-15 minutes after transfer for a different B. Outputs: /workspaces/kprog-raw/atetframe252/generate.rc, frame-evidence.json, candidate-comparisons.json, load-results.json when reserved, complete.json. The transfer address is read with hostname -I; port 20252. Generation alone has a 6 GiB limit; the guest has 16 GiB.
