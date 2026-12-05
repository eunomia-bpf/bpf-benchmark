# xframe75 mixed-width lifetime reconstruction

Candidate b1980958e8 reconstructs independent full-width lifetimes in private mixed-width cells from an unchanged frame root and an immediate. Byte-reaching definitions account for partial stores; joins, root changes and caller-saved register clobbers retain the original store. Other values and cell declarations remain. Scalar storage narrowing runs again after reconstruction. Ten lifetime tests and fourteen comparison tests pass.

The restored predecessor candidates are committed together at 113ab68ea9. The new implementation is 747e8c478e, with call-boundary handling at dc888c90a0 and scalar packing integration at b1980958e8. These commits remain in the task worktree and have not landed. They implement the design sentence “交给 stock eBPF verifier 做它平常那套安全分析” by preserving values during lowering; the standard checker is unchanged.

## Instruction evidence

Packed cell 98 is original cell 319. Its full-width stores at bb.192823 index 13 and bb.195015 index 13 store private cell 243 plus 172. Four full-width reads depend on each store; all retain the root. Packed cell 95 is original cell 314, whose full-width store at bb.188109 index 5 stores the same expression; ten dependent full-width reads retain the root. Indices here are machine_blocks body-line indices, including blank lines. Full reaching definitions and each read are recorded in full-width-definitions.json and lifetime-proofs.json.

## Per-cell layout measurements

These are focused transformations of the retained packed machine IR at 76e3eae542, using the final candidate's lifetime reconstruction and existing scalar packer. They measure individual cell effects; the complete generation from candidate source is still running.

| Transformation | Frame before | Frame after | Rounded chain before | Rounded chain after |
| --- | --- | --- | --- | --- |
| Cell 319 full-width lifetimes | 808 | 808 | 832 | 832 |
| Cells 319 and 314 full-width lifetimes | 808 | 800 | 832 | 800 |

The first transformation removes two stores and reconstructs eight reads. Adding cell 314 removes one further store and reconstructs ten more reads. Its remaining narrow lifetime can share an eight-byte cell with cell 319. The focused layout remains 288 bytes above the standard 512-byte chain bound. These layout measurements create no checker verdict.

## Counts and current generation

| Application | Named before | Named after | Retained application before | Retained application after |
| --- | --- | --- | --- | --- |
| Tetragon | 0/33 | 0/33 | 68/116 | 68/116 |
| Tracee | 0/19 | 0/19 | 132/165 | 132/165 |

Counts retain the predecessor receipt and census25. There are zero claims, checker loads, new verdicts and landings. Requests accepted earlier retain their existing records.

Generation of post-0s9h2j from b1980958e8 is running as process group 132959 (driver 132961), on CPUs 8-19 with a 6 GiB generation-process limit. Expected finish is approximately 2026-12-06 00:20 UTC. It writes generation.exit, generation.finished, bsame.log, measurement.json and measurement.finished under /workspaces/kprog-raw/xframe75. The callback compares against the retained xframe73 B and measures the rounded call chain. The task worktree /var/tmp/kprog-worktrees/kprog-xframe75 expires at 2026-12-06T02:43:46Z. Two incomplete source-generation attempts ended before a B was produced while the call boundary and scalar packing integration were completed; both logs remain. The broad packed-IR diagnostic ended before completion and its log remains; the two selected-cell measurements completed.

Next step: consume that generation's outputs and source identity. If B is same, retain its prior verdict without a load. If different and its rounded chain is at most 512 bytes, run vindex claim, stop on retained or busy, perform its first stock-checker load only when reserved, and add the verdict. Land with wt.sh land xframe75 only when a named request gains. Otherwise record the completed B and measured frame, save/drop the candidate worktree, and trace the next deepest surviving cell. Original cells 334, 321, 318 and 316 begin with MOV_ri 0 followed by a full-width store in bb.0; their subsequent partial writes and reaching reads remain to be traced. No checker acceptance is inferred from these initial zero definitions.

Raw logs, scripts, compressed selected machine IR and instruction evidence remain in /workspaces/kprog-raw/xframe75. Completed diagnostic compiler intermediates were removed after measurements; compiler-intermediate-cleanup.json names each path. The running generation's scratch remains in /var/tmp/kprog-tmp/xframe75/generate.
