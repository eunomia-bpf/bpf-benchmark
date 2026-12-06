aframe142: arm64 Tracee residual copy-tail sequence

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.
Tracee named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused.
Other applications: zero generations and loads; application totals remain with the coordinator census.

Candidate production commit: a29ac2f8321f962d915b2729f74561853518b971 — Select the arm64 native copy-tail sequence once (saved and dropped).
Generation and verification source: a29ac2f8321f962d915b2729f74561853518b971.
Restored the four-file saved lowering chain from aframe141. Freeze-open rows cite the measured B17957–B17965 tail-offset states. The tail now dispatches once on the three residual bits, selecting eight exact native 4/2/1-byte sequences instead of cloning 33 incoming offsets. Incoming offsets, memory widths and every register update remain native operations. Source P and the stock checker remain unchanged.
Focused validation: all 256 residual-byte inputs produce the exact original native operation traces; two nonmatching CFG/operand patterns are rejected. Eight cases emit 40 encoded operations. Python compilation passed.
Generation uses CPUs 8–19 and one process with a generation-only 6 GiB address-space limit. Guest loads are outside that limit.
Current candidate verdict: refused.
Generation exit: 0.
Bytecode comparison: different: rel .relkprobe/trusted sec kprobe/trusted.
Checker summary:
/workspaces/kprog-raw/aframe142/result/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.log.gz	refused	B-	0: R1=ctx() R10=fp0	processed=16777217	stack=440

Raw outputs and driver scripts: /workspaces/kprog-raw/aframe142.
Active processes at receipt time: none.
Expected outputs: generation.rc, bsame.txt, claim.rc, result/, load-summary.json, index-add.json, worktree-land.rc or worktree-drop.rc, postprocess.done.
Expected completion: generation normally takes several minutes; the detached Spark first load and upload follow generation. No session remains waiting.
Exact next step: Read the recorded first refusal and map its B instruction to the candidate source; measure the remaining dynamic tail-offset states before the next lowering change. Keep this B refusal indexed.
Blocker: the retained eb40d686b9 B is refused at the processing limit; the candidate outcome is refused.
