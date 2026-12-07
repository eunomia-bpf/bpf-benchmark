atetframe316: preserve the saved link-register tag independently of sibling tags.

Production candidates:
07ea518fc0 Carry native byte-comparison lowering into the next return-tag step.
853c26a543 Keep the saved link-register tag independent of sibling frame tags.
Design: a faithful ISA interpreter specialized to the target program.

Retained B at 4007a95e09/a769af6147: refused at B123173 / P0x1b7c after 3416031 processed, frame 472 B.
B at 6391bd5e8d: refused at B222136 / P0x1d48 after 2797109 processed, frame 472 B, rounded chain 480 B.
The retained log maps B155998-B156075 to the saved LR tag at slot 10: native offset -112 plus bias 192 gives byte 80. The packed word at fp-448 has var_off (0;0xbbb6090000000000); its selected nibble is (0;9). At B156408 the return dispatch retains a tag in 0..8 and reaches the existing rejection branch. Both earlier verdicts stay attached to their bytecode.
The candidate gives slot 10 an independent logical tag word. Every tag value, native byte value, flag and return-dispatch branch is preserved. Packed read/write checks cover six capacities; 32 focused tests pass.

State: changed B first verdict recorded; committed candidates saved and worktree removed
/workspaces/kprog-raw/atetframe316/results/atetframe316-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz	refused	B94682	The sequence of 65537 jumps is too complex.	processed=4405273	stack=464; first refusal P=None

Named counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts come from the coordinator census.
Source and verification-tool commit: 853c26a543578bb80b109b2cf10a241cfaa1b97b
Exact next step: Read candidate-instruction-evidence.json and candidate-loop-evidence.json, compare the first refusal with B222136 / P0x1d48 / 2797109 and B123173 / P0x1b7c / 3416031, then change the next measured native value while preserving semantics and flags. Restore candidates 07ea518fc0 and 853c26a543 in a fresh task worktree and load only a changed B once. A busy claim first requires its owner verdict.
generate.pid: 1492915
prepare.pid: 1493813
completion.pid: 1494705
Expected generation finish about 2026-12-07T12:01Z; completion deadline 2026-12-07T12:18Z. Raw output: /workspaces/kprog-raw/atetframe316/.
