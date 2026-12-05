# Arm64 Tracee measured-state continuation

Tracee post-TNNfTY: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Application-wide counts remain with the coordinator census.

Completed: restored all seven aframe76 commits onto cbd20483f1; captured the retained SSA-tag B once with the COMMON rotating logger; identified B11743-B11748 (6,244 visits each), R1/R5 and fp-128/R4 divergence, and P 0x2e04 bpf_probe_read_user. instruction-evidence.json records the mapping and sampled state differences. The capture contains 581,865 instruction records across 9,486 instruction indices.

Production candidates, both unlanded:
- 52804b7b93375084c87ff21056059e0003f22a08: Advance arm64 memory-tag transfer by destination words. Macro comparison: 532,480 matching states. Generated B differs from retained SSA B and received one claimed/indexed load: refused B22644 after 16,777,217 processed instructions; main/helper 472/32 B, rounded chain 512 B.
- 2117f591ca9904dd651c44b5cac29ea2157f28d5: Read aligned arm64 stack halfwords through their byte union. Macro comparison: 259,328 matching stack reads. Generated B differs from the striding B and received one claimed/indexed load: refused B22671 after 16,777,217 processed instructions; main/helper 472/32 B, rounded chain 512 B.

All nine commits are saved under /workspaces/kprog-raw/worktrees-saved/kprog-aframe77-20261205T122634Z. The task worktree was dropped. Verification tools remain at base cbd20483f1. No accepted request was generated or loaded. Both indexed refusals remain attached to their own B; the SSA B diagnostic leaves its retained refusal unchanged.

Exact next step: create the continuation worktree and restore the saved chain. Start from instruction-evidence.json, /workspaces/kprog-raw/aframe77/histogram.json, kprog/arm64/arm64_sim_local_bpf.h at ARM64_SIM_L_MEMORY_TAG_TRANSFER and ARM64_SIM_L_STACK_READ_OWNED_INTO, and kprog/verifier_range_shaping.h tag access macros. The byte-to-word stride still has an ordinary induction variable and dynamic packed-tag updates; implement a semantics-equivalent reduction of that measured transfer state, including its noncopy path, while reducing main frame from 472 B to at most 448 B for the 480 B rounded chain. The aligned-halfword view has already been generated and loaded with the outcome above. Preserve the independent saved-return tag and one-helper layout.

Compare the next B against /workspaces/kprog-raw/aframe77/gen-half/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o with bsame.py, then claim and load a distinct B once. Context is /workspaces/kprog-raw/aframe77/context.json. Existing package.py, Spark driver paths /home/yunwei37/kprog-verify/aframe77-{stride,half}, and batch-006/007 archives retain the load setup. Land only upon acceptance.

No generation, diagnostic, guest, transfer server or postprocessor remains running. Blockers: the processing limit and the 512 B rather than requested 480 B rounded chain. This session completes the prompt's measured-cause endpoint; acceptance remains open.

Note (coordinator 2026-12-05 13:5xZ, sixty-second review): the 480-byte chain target in this receipt came from the coordinator's aframe77 prompt and was a coordinator error; the bound is a call chain within 512 bytes after rounding each frame up to 32 (COMMON.md helper-layout line), which 480 + 32 meets.
