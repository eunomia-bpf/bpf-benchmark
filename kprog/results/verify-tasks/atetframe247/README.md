atetframe247: byte-interference arena packing.

Candidates: 72cd598834 packs the restored cb1e1a36ec/e55806ecc6 chain; 38be865a05 records complete arena interference evidence and permanently live address bytes. Source: 38be865a05bde031e0227a357c06c5698f9a154e. Design basis: kprog/docs/design.md validation step 2 specializes the faithful ISA interpreter to P and compiles B before ordinary static checking. Address-taken objects occupy disjoint permanently live regions; relative pointer offsets remain intact. Byte packing precedes whole-cell coalescing.

Validation: 28 focused tests pass (8 byte storage, 8 reconstructed values, 12 provenance). Tests cover partial writes, dead writes, both branch paths, inline metadata, disjoint address-taken objects and preserved FI offsets. A retained-MIR compiler check returned exit 0. Retained atetframe245 B remains refused with frame 584 B and 240901 instructions. Earlier atetframe243 analysis records 472 B direct live set plus 40 B address-taken storage; fresh allocation-stage evidence remains separate.

New frame: 584 B. Instructions: 240901. New verdicts: ['refused']. State: saved-and-dropped. Error: none.
Named counts before -> after: Tetragon 0/1 -> 0/1. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain the coordinator census. Same B and retained claims reuse verdicts; busy claims skip loads. Verification source is in candidate-comparisons.json.

Exact next step: Restore 38be865a05bde031e0227a357c06c5698f9a154e in a new task worktree. Inspect arena-evidence.json and frame-evidence.json. Compare the peak byte live set with packed bytes at the physical spill stage. If frame > 512 B, improve placement at the measured stage. If generation failed, inspect generation.log. If the indexed verdict reaches the processing limit, capture this B once with agenerr21 diagnose.py and analyze.py, then change only the measured instruction.
Blockers: see measured frame, arena evidence and indexed verdict
Raw output: /workspaces/kprog-raw/atetframe247. Generation PID 948484; completion PID 950571. Expected generation 2-10 minutes, Spark first verdict 5-15 minutes after transfer. Expected: generate.rc, arena-evidence.json, frame-evidence.json, candidate-comparisons.json, load-results.json, complete.json. Guest 16 GiB; generation alone 6 GiB. Relay uses the current pod address, port 20247.
