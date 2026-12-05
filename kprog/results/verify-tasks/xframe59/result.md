# Native-frame and auxiliary-frame split

The named step is complete: both pilots have a native-versus-auxiliary allocation split and a completed spill-rematerialization measurement. The experiment is kept as a compiler-suffix measurement; production sources are unchanged.

| Application / pilot | Native entry locals | Native saved registers | Native entry explicit frame | P byte arena in map | P byte mirrors on B stack | B frame before | Pointer representatives | Register spills | Iterator/byte cells | Alignment |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tracee / post-MtIuQx | 312 | 48 | 360 | 360 | 0 | 640 | 368 | 228 | 27 | 17 |
| Tetragon / post-6yvtCV | 264 | 48 | 312 | 488 | 0 | 1016 | 464 | 548 | 0 | 4 |

Native entry depth is the explicit six pushes plus prologue subtraction, excluding the incoming return address and callee frames. The arena can cover more than the entry frame. Native prologues, input identities and allocation sums are in peak-split.json; frame-cells files enumerate the allocated slots. These are the physical B frame allocation at its maximum offset, rather than a claim that every declared cell is simultaneously live on one execution path.

Both existing B inputs already place native stack bytes in .bss.kprog_stack. Pointer representatives are typed sidecars for those bytes and for simulation state; they are counted separately from native byte mirrors. Register spills, iterator state, byte cells and alignment are auxiliary. Moving the already-mapped native byte arena again would leave these B-stack cells unchanged. Moving pointer representatives into byte storage would require a separate derivation preserving pointer types at each read.

The measurement removes redundant constant/global-base spill storage by ordinary machine-level rematerialization. Recipes retain exact constants and immutable global addresses, merge only equal recipes across predecessors, and preserve unknown definitions and unsupported uses. run.py contains the exact compiler suffix; remat-spills.py contains its transformation.

| Pilot | Before frame | After frame | Rounded chain after | Removed spill cells | Replaced reads | Suffix wall seconds | bsame |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| post-MtIuQx | 640 | 632 | 640 | 1 | 3 | 16.12 | different |
| post-6yvtCV | 1016 | 1016 | 1024 | 0 | 31 | 62.60 | different |

Tracee slot 632 was removed. Its two reads were reconstructed; one other spill read was reconstructed. Tetragon retained every spill cell. measurements.json records the per-slot changes, executable-section comparisons and measured times. Time covers the suffix transformation and llc compilation, rather than fresh full gen.py generation.

The replay inputs were generated at 5a596aad976ba2952dff96c896a768d1ec5e54ee. Worktree xframe59 began at 9458af6c2c. Its packet_bounds_ir.cpp, verifier_shaping.py and x86_sim_local_bpf.h match the replay source byte-for-byte; source-identity.json records the checks. Retained xframe52 objects keep their recorded Tracee 640 B and Tetragon 728 B (rounded 736 B) frames. The newer Tetragon replay is separately recorded at 1016 B.

Neither candidate's rounded chain fits 512 B. No checker claim, load or verdict was issued. No production source or freeze row changed, and no production commit was landed. The task worktree was dropped after preserving the receipt.

| Named application pilot | Accepted before | Accepted after |
| --- | ---: | ---: |
| Tracee / post-MtIuQx | 0/1 | 0/1 |
| Tetragon / post-6yvtCV | 0/1 | 0/1 |

The 19-Tracee/33-Tetragon cohort and full-application counts were not refreshed. Their retained verdicts remain with their recorded objects and commits.

All jobs completed; there are no background PIDs. Raw objects, scripts and compiler logs remain at /workspaces/kprog-raw/xframe59; machine intermediates are at /var/tmp/kprog-tmp/xframe59. Generation processes used CPUs 8-10 and the 6 GB process limit. No timing or performance run occurred.

Exact next step: target typed representative storage rather than the native byte arena. Start from /var/tmp/kprog-tmp/xframe57/post-MtIuQx/trusted_x86.bpf.packed.mir and the post-MtIuQx-frame-cells.json allocation list: 368 B of local pointer storage dominates its 632 B candidate. Tracee slot 494 still has the captured pointer/tag relation documented by xframe58 stores.tsv and reads.tsv under kprog/results/verify-tasks/xframe58 (full graphs in /workspaces/kprog-raw/xframe58). Derive a tag-correlated reconstruction that eliminates complete representative cells while retaining every reaching definition; the previous one-cell promotion kept a 640 B frame. For Tetragon start from its same-named xframe57 machine input and the 548 B register-spill list, and extend rematerialization only when the saved register can be proven identical to a still-available source cell throughout its live range. A route that reaches a rounded chain of 512 B requires fresh worktree gen.py generation, bsame comparison, then the first claim/load/add and landing.
