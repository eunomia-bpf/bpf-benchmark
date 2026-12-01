# Cilium packet-class generation replay and x86 OTel refusal grouping (2026-12-01)

## Cilium generation with the packaged generator

Each of the 60 x86 Cilium requests of the 2026-12-01 frozen check (run
x86_kvm_corpus_20261201_011952_094319) names its entry symbol and native
sha256 in artifacts.json; every sha256 equals one object under
vendor/build/native-bpf/x86/stage/cilium (the d29537538491 reference objects),
so each request resolves to one exact object and symbol. B was generated for
all 60 with the generator packaged in bpf-benchmark/kprog:current
(kprog-service, packet-bounds equal to the build with commit a3601435bf),
using each request's recorded metadata.json: 60 of 60 generated, 0 errors
(x86 stock verdicts of the earlier check: 13 accepted, 47 packet bounds).
The same 60 symbols on arm64 use natives built from master by
`make -C vendor/bpf ARCH=arm64 NATIVE_OUT=/var/tmp/kprog-tmp/packet/nout native-cilium`
and the x86 request metadata as map context (the arm64 request metadata of
the check4 run was not retained); the generator ran from the working tree
on the host: 60 of 60 generated, 0 errors. Per-entry rows: cilium-generation.json.
No guest load was run here: the x86 stock-verifier replay of this image is the
frozen check running under another worker, and the arm64 guest belongs to the
arm lane. The generation counts above are not verifier verdicts.

## x86 OTel refusals (13 of 14), grouped by source construct

Evidence: x86-verify-20261201/verdicts.json.gz and B regenerated from each
request (generated source and objdump of B inspected).

| Group | Programs | Construct in B | Cause |
|---|---|---|---|
| Raw load from a scalar kernel pointer | read_task_struct, perf_unwind_stop, perf_unwind_perl, native_tracer_entry, perf_unwind_ruby (store to address 0) | `if r<0x1000 goto; r=unspec&1; if r goto; r9=*(u64*)(r3+0)` | P's load carries a read-recovery fixup; B copies the direct access. Commit d29b5b8ead (fixed-memory-semantics-20261130) removed the earlier bpf_probe_read_kernel route on purpose, so this is a design decision, not a lost fact |
| Pointer-minus-arena with unbounded operand | perf_unwind_native, perf_unwind_hotspot, perf_unwind_v8, perf_unwind_dotnet | `r3=*(u64*)(r10-48); r3 -= r0` (r0 = .bss.kprog_stack value) | a stack pointer saved by P as raw bits returns as an unbounded scalar; B loses the pointer's arena range |
| Unbounded index into a map value | perf_go_labels | `r0 += r1` then probe_read_user dest | index from the per-CPU record walk has no bound in B |
| Context pointer advanced before the load | tracepoint__sched_process_free, custom__generic | `r1 += 12; r7=*(u32*)(r1+0)` | B forms base+disp and loads at +0 |
| Frame above 512 bytes | perf_unwind_python | `*(u64*)(r10-560)=r0` | native frame exceeds the BPF stack |

### Rule implemented: context displacement stays in the load

A context-tagged fixed load now reads through `base + displacement` pointer
arithmetic, so the displacement is in the load instruction. x86_sim_local_bpf.h
changes only the BPF-only branch (+22/-5); Clight, host and native P stay
byte-identical. Offline check: regenerating tracepoint__sched_process_free
turns `r1=r6; r1+=0xc; r7=*(u32*)(r1+0)` into `r7=*(u32*)(r6+0xc)`;
perf_unwind_php and read_task_struct still generate. custom__generic keeps its
refusal: its context reads there are `cmp QWORD PTR [rbx+0xa0],imm` and
`mov rdi,[rdi+0xa0]` through the compare-memory operation, which is the next
site of the same rule. No stock-verifier run of the changed B was made.

## Remaining
Stock-verifier loads of the regenerated B (x86 and arm64 Cilium, OTel), the
compare-memory ctx site, the spilled-stack-pointer range group (4 programs, the
largest generator-side group), and the 5-program scalar group, which needs an
operator decision on direct kernel loads versus the probe-read route.
