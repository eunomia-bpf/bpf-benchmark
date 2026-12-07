atetframe314: equivalent native condition spelling in bounded byte comparison.

Production candidates:
fda238536c Restore native word-copy lowering for the next bounded comparison step.
f00f32692d Preserve bounded native byte-comparison iteration.
0d85978ba3 Retain native instruction positions in bounded comparison source maps.
6391bd5e8d Recognize equivalent CC conditions in bounded native byte comparisons.
Design: faithful ISA interpretation specialized to the target program.

The retained B at a769af6147 is the same executable artifact as B at 4007a95e09: digest 6c5c1881991b5b4ee4801e24249024b69affd6bf78d61a0aba01b6fc3a515b87. It keeps its refusal after 3416031 processed instructions at B123173 / P0x1b7c, frame 472 B, rounded chain 480 B. Zero new claims or loads for this retained B.
The native CSEL operations at P0x1b98 and P0x1ba4 use CC, condition code 3, equivalent to LO. The predecessor's recognizer required LO. Matching the alias recognizes the measured loop at P0x1b70 and covers its 19 following instructions. Ordered reads, native registers, flags and exits remain unchanged.
The bounded comparison suite passes three tests, including 103424 native-step cases in each of host and numeric-iterator forms. Eight focused frame and interval suites pass. Real native disassembly matching passes.

State: generation in progress


Named counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts come from the coordinator census.
Source and verification-tool commit: 6391bd5e8df43454bf53be2f13ca757041c0a027
Exact next step: Read generation and preparation outputs; compare with bsame, honor the shared verdict claim, and collect the one changed-bytecode load. The detached completion driver performs these steps and lands only an acceptance.
generate.pid: 1475585
prepare.pid: 1476940
completion.pid: 1477851
Expected generation finish about 2026-12-07T11:43Z; completion deadline 2026-12-07T11:57Z. Raw output: /workspaces/kprog-raw/atetframe314/.
