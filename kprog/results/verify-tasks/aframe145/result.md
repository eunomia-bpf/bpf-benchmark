aframe145: arm64 Tracee residual copy-tail sequence

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.
Tracee named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused.
Other applications: zero generations and loads; application totals remain with the coordinator census.

Candidate production commit: 5244693ff99860b1d476e76d666ce3c78032d51f — Lower native arm64 copy-tail stores through their stack coordinate (in task worktree).
Generation and verification source: 5244693ff99860b1d476e76d666ce3c78032d51f.
Restored the saved a29ac2f832 lowering chain. The measured P0x3304/P0x3318/P0x332c stores now use their native SP+104 stack coordinate directly, preserving the current zero-extended W9 index, byte widths, ownership rules and all register updates. This removes repeated general destination-tag dispatch. Freeze-open evidence names the aframe144 instruction capture.
Focused validation: all 256 residual-byte inputs produce the exact original native operation traces; two nonmatching CFG/operand patterns are rejected. Eight residual cases retain the native operation order. Stack-coordinate arithmetic matched 2,208 input combinations including W9 wraparound and nonaligned initial indices. Python compilation passed.
Generation uses CPUs 8–19 and one process with a generation-only 6 GiB address-space limit. Guest loads are outside that limit.
Current candidate verdict: pending.

Raw outputs and driver scripts: /workspaces/kprog-raw/aframe145.
Active processes at receipt time: generation PID 490849, continuation PID 491579.
Expected outputs: generation.rc, bsame.txt, claim.rc, result/, load-summary.json, index-add.json, worktree-land.rc or worktree-drop.rc, postprocess.done.
Expected completion: generation normally takes several minutes; the detached Spark first load and upload follow generation. No session remains waiting.
Exact next step: The detached continuation runs bsame.py against the aframe142 retained B after generation; same reuses its verdict. A changed B is claimed; reserved permits one Spark load, retained and busy skip loading. The upload callback indexes the verdict and lands acceptance or saves and drops a refused candidate. Read postprocess.done and the final receipt after upload.
Blocker: the retained a29ac2f832 B is refused at the processing limit; the candidate outcome is pending.
