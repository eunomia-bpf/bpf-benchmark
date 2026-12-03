# Tracee masked source-range candidate

Candidate commit 8a85193bad implements masked range propagation and an independent stack-load matcher. It changes 48 production lines added and 15 removed in the two arm64 generator files. No production change landed: both named programs remain refused. The candidate is saved under /workspaces/kprog-raw/worktrees-saved/kprog-aptradd12-20261203T061419Z and candidate.patch. The task worktree was dropped after generation and both single loads completed.

| Application and scope | Before | After |
|---|---|---|
| Tracee, two newly generated named requests | 0 accepted / 2 refused | 0 accepted / 2 refused |
| Tracee, inherited 44-request cohort | 0 accepted / 38 refused / 6 generation errors | 0 accepted / 39 refused / 5 generation errors |

The cohort change collects the already running aptradd9 result for post-XJuVim. Unchanged requests retain their inherited results. Whole-application and all-program counts come from the coordinator census.

| Request | Before, retained run | This run |
|---|---|---|
| post-7wxpvs | aptradd5: refused B59274, map-range maximum, 14034 processed | aptradd12: refused B9977, invalid func unknown#-1, 9583 processed |
| post-HV0meE | aptradd5: refused B67192, map-range maximum, 713199 processed | aptradd12: refused B12691, invalid access to map value, 5152 processed |
| post-XJuVim | aptradd11 checkpoint: generation error retained while generation was pending | aptradd9 collected: refused B130740, processed-instruction limit, 16777217 processed |

## Candidate and checks

The matcher recognizes UBFX projections with masks 0xffffffff and 0xffff. It also recognizes one intervening LDR from SP when the destination differs from the slice and source registers and there is no incoming edge into that load or the comparison. Native incoming edges at the slice remain intact. The branch compares the same masked source projection and leaves the full register and CMP flag computation unchanged. An explicit BPF branch prevents LLVM from replacing the comparison with a different masked temporary.

The design sentence followed is in kprog/docs/design.md: “用一个目标 ISA 的忠实解释器 I（不插任何检查的纯翻译器）”. The candidate expresses an existing native branch and adds no runtime refusal. The semantic check passed 1048576 masked/unmasked cases for HI, CS, LS and CC, preserving the full source, slice and CMP flag operands. Python compilation and git diff --check passed. Two preliminary isolated renderer checks stopped for missing context section and original map declarations; full generate-post subsequently produced both B objects successfully. Each newly generated B had one stock-verifier load on spark1.

Generation used 8a85193bad with no uncommitted source diff. gen.py commit: c6db3ef927932077af2c9cbe7b9507c483d222f9. verify_guest.py: 8991e944c9c63730bac0b60e84d43ad8ffc7a415. verify_b.cpp: 270188eed92fbcc3152e253a90ba61b86371f2b1. Kernel SHA-256: 0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265. The snapshot includes B/proof/tool/log hashes.

## Checker evidence

post-7wxpvs reaches B9975 with W2=0, takes the edge to B9977 and calls helper -1. The object disassembly retains that call with no relocation. The checker prints invalid func unknown#-1. This occurs before the old refusing map store; this run establishes no acceptance of that store.

post-HV0meE reaches B12665 with R1=276. B12666 loads the 256-byte .bss.kprog_stac map value, and B12668 adds 276. At B12691 the key pointer in R2 is outside that map: value_size=256 off=276 size=260. The map passed in R1 has key size 260 and value size 16. The checker refuses bpf_map_lookup_elem. P-side versus translation-side attribution is still open for both new first errors.

post-XJuVim's existing aptradd9 load stopped at B130740 with 16777217 processed instructions. The final predecessor job was stopped by its feeder after all seven generated requests had results. Its recorded server PID 1306451 was stopped, and wt.sh drop aptradd9 saved the worktree and removed it. No retained B was loaded again.

## Exact next step

Start from evidence.tar.gz, candidate.patch, snapshot.json and the raw generated objects under /workspaces/kprog-raw/aptradd12/gen/. Attribute the two earlier refusals before another generation: map B9977 (object byte address 0x137c8) and B12691 (0x18c98) through their debug locations to the native instructions and simulator tag/stack operations. The call -1 definition and the memory-address and stack representation macros are in kprog/arm64/arm64_sim_local_bpf.h. Preserve the existing refusal when P has the corresponding real defect. The original range comparison remains an acceptance follow-up, not an established gain.

Review the candidate's immediate operand width before reusing the generalized matcher: its assembly constraint currently takes an immediate LIMIT while matching unsigned 32-bit projections. Then generate changed B for the relevant requests, and check post-RMTm3H, post-bVURI0 and post-lsLPcf if the named problem gains. Land only on an acceptance gain with none lost. The candidate, aptradd9 worktree and temporary compiler outputs have been saved or removed; both task Spark workers exited and task transfer servers were stopped.
