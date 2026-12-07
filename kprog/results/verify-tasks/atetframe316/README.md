atetframe316: preserve the saved link-register tag independently of sibling tags.

Production candidates:
07ea518fc0 Carry native byte-comparison lowering into the next return-tag step.
853c26a543 Keep the saved link-register tag independent of sibling frame tags.
Design: a faithful ISA interpreter specialized to the target program.

Retained B at 4007a95e09/a769af6147: refused at B123173 / P0x1b7c after 3416031 processed, frame 472 B.
B at 6391bd5e8d: refused at B222136 / P0x1d48 after 2797109 processed, frame 472 B, rounded chain 480 B.
The retained log maps B155998-B156075 to the saved LR tag at slot 10: native offset -112 plus bias 192 gives byte 80. The packed word at fp-448 has var_off (0;0xbbb6090000000000); its selected nibble is (0;9). At B156408 the return dispatch retains a tag in 0..8 and reaches the existing rejection branch. Both earlier verdicts stay attached to their bytecode.
The candidate gives slot 10 an independent logical tag word. Every tag value, native byte value, flag and return-dispatch branch is preserved. Packed read/write checks cover six capacities; 32 focused tests pass.

State: continuation required
Traceback (most recent call last):
  File "/workspaces/kprog-raw/atetframe316/completion.py", line 37, in <module>
    save(state)
  File "/workspaces/kprog-raw/atetframe316/completion.py", line 16, in save
    run(['bash',str(C/'csub/commit.sh'),'atetframe316-final',str(R/'receipt-message-final.txt'),*paths],'receipt-commit-final.log')
  File "/workspaces/kprog-raw/atetframe316/completion.py", line 6, in run
    if p.returncode:raise RuntimeError(name+' exit '+str(p.returncode))
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
RuntimeError: receipt-commit-final.log exit 3


Named counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts come from the coordinator census.
Source and verification-tool commit: 853c26a543578bb80b109b2cf10a241cfaa1b97b
Exact next step: Read completion-error.txt and preserved generation, comparison and load outputs. Resume the first incomplete step without repeating a claim or load; restore committed candidates in a fresh worktree if needed.
generate.pid: 1492915
prepare.pid: 1493813
completion.pid: 1494705
Expected generation finish about 2026-12-07T12:01Z; completion deadline 2026-12-07T12:18Z. Raw output: /workspaces/kprog-raw/atetframe316/.
