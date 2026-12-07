atetframe333: retain the exact unsigned endpoint interval at iterator creation.

Candidate commits, pending landing unless the state below says landed:
717339cca2 Carry native byte-comparison lowering into the next return-tag step
eef210574d Keep the saved link-register tag independent of sibling frame tags
b022030917 Express native byte case selection with equivalent arithmetic
ac0f60ade9 Hoist the invariant native byte comparison equality bound
cfffd75892 Use the remaining native length for the byte search exit
40c51a26e2 Compute the native byte comparison endpoint with unsigned arithmetic
ad1a895352 Keep the byte endpoint borrow as an arithmetic scalar
61c25ad0f6 Retain the constant logical shift in native byte endpoint lowering
6cb269134c Preserve the native byte endpoint interval during iterator conversion
5a9e43ca8b Retain the unsigned native endpoint interval at iterator creation
Design: a faithful ISA interpreter specialized to the target program (kprog/docs/design.md).
Candidate 5a9e43ca8b expresses min(X10,100) as an unsigned conditional before integer conversion. Ordered reads, registers, NZCV and native exits remain as P specifies.
Seven focused tests pass, including the ordered-read/register/NZCV comparison on both preprocessing paths.

Retained predecessor c0fa419b47: refused B94623 / P0x1b70, processed 4715861, jump sequence 65537, direct frame 464 B and rounded chain 480 B. Its existing verdict was read once with zero claims or verdict loads.
One permitted diagnostic capture was collected, with the same final instruction and processed count; the indexed verdict remains unchanged. The full-state log is in diagnostic-evidence.tar.gz. Its shortened loader log lacks the final status text, while the full-state log retains the final refusal and counts.
The capture has 32740 visits to B94621 and B94623. At iterator creation R7 has endpoint interval 0..255 although P compares X10 against byte position X11 and the exact endpoint is min(X10,100). Changing outer fields are R6 (native X9 map pointer), R9 (native X10 remaining length), fp-176 (native X8 position), and fp-144 (two observed scalar intervals). Reference ids differ in fp-456 as iterators are created and destroyed. See observed-loop-states.json for observed annotations and state examples.
P0x1b5c increments X8, P0x1b60 decrements X10, P0x1b64 advances X9, P0x1b68 compares X8 with X24; the established X8+X10=X24 relation makes the outer equality equivalent to X10==0. P0x1b74 compares X10 with X11. Native disassembly and B source mappings are retained.
The capture's most frequent explicit resumed edges are B51226->B62423 and B62411->B62423 (2048 each). Repeated visits around P0x1b70 are forward iterations along the iterator NULL path; the retained sparse log's visit histogram alone did not distinguish these from resumed edges.

State: retained verdict reused; zero loads; committed candidate saved and worktree removed
{"comparison": "different: btf rel .relkprobe/trusted sec kprobe/trusted", "source_commit": "5a9e43ca8b3a1e945547d47f19829f97a677748e"}; {"verdict": "refused", "task": "atetframe322", "log": "/workspaces/kprog-raw/atetframe322/results/atetframe322-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz"}
Named counts before -> after: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Full application counts come from the coordinator census.
Source and verification-tool commit: 5a9e43ca8b3a1e945547d47f19829f97a677748e
Exact next step: Read the new endpoint interval in lowering-evidence.json and its first verdict in candidate-instruction-evidence.json. Compare with the c0fa419b47 capture: outer X9 pointer, X10 remaining length, X8 position. Continue at the measured native induction while preserving its full argument domain, ordered reads and flags. The c0fa419b47 capture is complete; reuse it. For busy reservations, read the owner verdict without another load.
Jobs: generate PID 1631060; completion PID 1634722; capture-map PID 1631061. Generation started near 14:16Z, expected near 14:27Z; completion deadline near 14:44Z. The driver checks frames, compares with retained c0fa419b47 B using bsame.py, claims changed B once, loads once in a 16 GiB guest, indexes the verdict, and lands on acceptance or saves/drops on refusal.
Raw output: /workspaces/kprog-raw/atetframe333/. Spark work directory: /home/yunwei37/kprog-verify/atetframe333. Capture transfer port 57333; candidate transfer port 57334, pod 10.42.1.20.
