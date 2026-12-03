# Context and map argument diagnosis

Run: xctx3. Source inspected: 7abe4729e982175b5371556b0655e9123a56a4f3. Retained census: kprog/results/verify-census-x86/20261203T1140Z, generation source 10bc606d7d8e499568df55f2004dc3906a2ffda0. The retained loads used verification utility c6db3ef927932077af2c9cbe7b9507c483d222f9. This step read the existing evidence and performed zero generations and zero loads.

| Application | Named accepted before | Named accepted after | Named refused | Census accepted/loaded before and after |
|---|---:|---:|---:|---:|
| bcc | 0/1 | 0/1 | 1 | 24/25 |
| tracee | 0/13 | 0/13 | 13 | 39/165 |

These are retained verdicts. The complete retained census remains 183/385 accepted; this step produces no new census. requests-summary.tsv names all 14 requests, their first refusal, B index, processed instructions, stack and original evidence paths. vlog-summary.tsv contains the initial one-line summaries from the retained logs.

## post-AgV8jz: B-side context access representation

The retained stock checker refuses B120, `r2 = *(u16 *)(r2 + 0)`, after B117 copies the original ctx from R1 to R2, B118 adds 30, and B119 tests the signed address. Its message is `dereference of modified ctx ptr R2 off=30 disallowed`, with 111 processed instructions and stack depth 200.

P+0x9d is `lea 0x1e(%rdi), %rax`; P+0xa1 tests RAX; P+0xa4 branches with `jns` to P+0x5de; P+0xaa is `movzwl (%rax), %eax`. The P instruction behind B120 is P+0xaa. The generated object's debug line for B120 is trusted_x86.bpf.c:120; B117/B118 map to line 110 and B119 to line 116. The P hash is a31e9e0f75bb856182b2cbd5b43f2fe6b971397236fb53e1b532067b6bb89d1a.

The retained B section is `tracepoint/trusted/trusted`; request metadata has prog_type=5. In the inspected source and the census generation source, `memory_access_typing::canonical_context_loads` explicitly selects only `kprobe` and `kprobe/` sections. Consequently this tracepoint receives no original-context-plus-constant-load canonicalization. This identifies a B-side section-eligibility gap; it does not establish a P-side safety defect or predict the next checker verdict.

The next implementation belongs to the existing memory access typing pass invoked by kprog/verifier_shaping.py:memory_access_typing. Preserve the signed-address comparison and branch from P. At the proven load, retain the original context as the memory base and encode 30 in the memory operand. Any new refusal remains its own recorded result. post-AgV8jz-evidence.txt contains the bounded native, checker and source excerpts.

The other 13 requests retain their census verdicts and await instruction-level diagnosis. No production file changed. The task worktree was dropped after this diagnosis.
