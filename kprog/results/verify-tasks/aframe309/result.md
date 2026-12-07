aframe309: above frame limit; unloaded. Candidate 047d21e4fbaf5c5766e23258f82615a4752fb457; cleanup saved and dropped.

The native must-nonstack and non-return source facts remove coordinate reconstruction at a single-register stack store while retaining its value, tag and native flags. Focused source-fact checks select only aliases=False with ghost=False; stack, return and unknown facts retain their existing lowering. Python syntax checks passed.

Retained verdicts: B at 7049ffee62 refused at B144708 / P+0x5d40 after 5120 processed; B at 65d9090bd8 refused at B1993 / P+0x90 after 1031 processed, frames 480/16 B, rounded chain 512 B.

New frames [656, 56] B; rounded chain 736 B; metadata agreement True.

comparison.txt: different: btf rel .rel.text rel .relkprobe/trusted sec .text sec kprobe/trusted

Counts before -> after: BCC 23/23 -> 23/23; Cilium 28/28 -> 28/28; Katran 1/1 -> 1/1; OTel 6/13 -> 6/13; Tetragon 66/115 -> 66/115; Tracee 140/169 -> 140/169; arm64 264/349 -> 264/349; post-HZ4h1r 0/1 -> 0/1.

Exact next step: Measure remaining allocation and spill slots of this candidate, then reduce the measured frame cost before any load.
