# Tracee post-LSEu4v register-read refusal and current first verdict

The named request was generated at master 1cf2ba037550d7507f11ce20a6fcd2260204a696 in its task worktree. Its B differs from the retained census B at 252f7ed9822c22cf9d1bf84ffff1127d948164e3 (btf, .relkprobe/trusted, .rodata, kprobe/trusted). The shared verdict index granted its first load. One stock-verifier load ran through kprog/verify/run_guest.sh, with verification-tool commit 508fd438b146880fc4b7de0b44b8087745cb7257 and the recorded request/map/inner-map context. The resulting refusal was durably added to the index.

| B source commit | Verdict | First refusal | B index | Processed instructions | Stack bytes |
|---|---|---|---:|---:|---:|
| 252f7ed982 | refused | R2 !read_ok | 146127 | 359463 | 400 |
| 1cf2ba0375 | refused | R2 invalid mem access 'scalar' | 254105 | 1376732 | 416 |

## Retained register-read cause

The associated P byte-copy loop starts with xor ecx,ecx at 0x1b7f, compares RCX with 4095 at 0x1b81, reads a recovered byte with movzx edx,BYTE PTR [rax+rcx] at 0x1b8a, stores it to [rbp+rcx] at 0x1b8e, and increments RCX. Its positive literal bound requires a first iteration.

The retained B numeric iterator takes its drained edge immediately at B146088. B146114 destroys the iterator, clobbering caller registers. With count zero, B146118 bypasses the byte reload at B146119, and B146126 reaches B146127: *(u64 *)(r10 -224) = r2. R2 has no definition after the iterator calls on that path. The checker lacks a defined register value for that compiler-generated spill. baseline-refusal-window.txt preserves the exact register state and branches. The retained refusal belongs to that B.

## Current first refusal

The newly generated B's first refusal corresponds to P 0x4ed5, mov BYTE PTR [rax+rdx],sil, in another byte-copy loop. P restores RAX from its stack at 0x4e90. On the retained current path, B254846 loads the destination bits from .bss.kprog_stack + 0; B254848 masks the saved tag to its low nibble, which is zero. B254921 saves the untyped value to fp-224. B253889 reloads that scalar into R4; B253894/B253895 form R2 as the zero copy index plus R4. B254105 stores one byte through R2. The checker has a scalar rather than a typed destination pointer.

current-destination-producers.txt, current-refusal-window.txt and current-P-loop.txt preserve those observations. The reason the saved native stack pointer lost its type remains the next compiler investigation. This receipt records the current refusal without classifying the native program as unsafe.

Tracee among named requests: 0/1 accepted before and 0/1 after, with one refused after; zero gains and zero accepted losses. Other applications have zero requests in this task. application-counts.tsv preserves the fixed census's separate per-application counts at 252f7ed982; no application-wide recount was performed.

Production changes: 0 lines. One B was generated and loaded once; the native proof object's SHA-256 matches the retained proof object. P, the checker and verification utilities have zero changes. No performance runs occurred. Raw B, logs, context and generation records remain under /workspaces/kprog-raw/xreadok/. The task worktree is dropped; the receipt is committed through the shared-tree receipt helper.

## Next step

Start from result.md to trace the saved pointer tag and repair its faithful representation. Existing recorded B verdicts remain attached to their respective B objects.
