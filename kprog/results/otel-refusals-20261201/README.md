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

## Update: scalar group is a P-side finding; context rule reaches compare-memory

Coordinator decision 2026-12-01: B stays faithful to P. Fixed loads in B are
plain loads because P's are plain loads, and the native path has no
exception-table fixups, so the refusal of a direct load from a scalar kernel
pointer (read_task_struct, perf_unwind_stop, perf_unwind_perl,
native_tracer_entry, the null store of perf_unwind_ruby, and the `mov rdi,
[rdi+0xa0]` read of custom__generic) is a finding about P. The probe-read
route stays removed. A P-side change (fault fixups for inline kernel reads on
arm64) is a later task.

The context-displacement rule now also covers the ALU/compare-memory read
(`cmp QWORD PTR [rbx+0xa0],imm`, READ_MEM_VALUE) arm in x86_sim_local_bpf.h:
custom__generic's B loads `r1 = *(u64 *)(r2 + 0xa0)` where it had
`r1 = r2; r1 += 0xa0; r1 = *(u64 *)(r1 + 0x0)`. check_ctx_displacement.py
regenerates the three retained requests and asserts the refused shapes are
gone (29 direct context loads in custom__generic) while perf_unwind_php still
generates. custom__generic still ends in the scalar group above.

## Rule: arena difference laundering (spilled stack pointer minus arena base)

The four programs refused with 'math between map_value pointer and register
with unbounded min value' (perf_unwind_native, perf_unwind_hotspot,
perf_unwind_v8, perf_unwind_dotnet) subtract the arena base, a map value, from
a saved stack pointer that came back from arena memory as a scalar. Real B:
`r3 = *(u64*)(r10-48); r0 = <arena map value>; r3 -= r0`, in IR
`sub (add phi, -392), ptrtoint(@__x86_sim_stack_arena)` with a phi minuend.
packet_bounds_ir.cpp now rewrites a 64-bit subtraction whose subtrahend is the
arena base (plus a constant) and whose minuend is not provably pointer-derived:
both operands go through one volatile 64-bit word of the same map
(`kprog_launder_word`, section .bss.kprog_stack), so the verifier sees scalar
minus scalar. Pointer-derived minuends keep their pointer difference. B only;
P is untouched. check_arena_differences.py: 9 synthetic cases (3 positive, 6
negative: pointer-derived minuend, other section, external arena, scalar
subtrahend, arena as minuend, 32-bit) and the real requests: perf_unwind_native
13, hotspot 18, v8 43, dotnet 71 laundered, perf_unwind_php (accepted) 0.
Generation of all five still succeeds. No stock-verifier run of the new B: that
needs an image that carries the rule.

## Replay at e7443c360b + 88b2cd4253 (x86, 2026-12-01 06:58-07:30Z)

Guest: 4 vCPU, 16 GB on CPUs 0-7, frozen entry, 1 sample of 10 s. Image tar
.cache/container-images/x86_64-runner-runtime.regen-e7443c3.image.tar (config
1deca7b571bf; the local tag bpf-benchmark/kprog:current was 5c294ebf54af at the
time; the tar carries the generator files of e7443c360b). It does not carry
the arena rule (37c0b2625a) or the config-threshold mask (167f1ee044).

Cilium: 135 verdicts (same request set as the earlier 135): 33 -> 56 accepted;
of the 60 retained requests 12 flipped from refused to accepted (cil_from_container,
cil_to_container, tail_handle_arp, tail_handle_ipv4_from_host,
tail_no_service_ipv4 and others), 13 stay accepted, 35 stay refused. Packet
refusals fell from 102 to 27 (cil_from_host, cil_from_netdev, cil_to_netdev:
the config-threshold shape). The other refusals now end in
"invalid mem access 'scalar'" (52): raw loads from scalar kernel pointers
behind the read-recovery guard, and a load from the constant kallsyms address
of jiffies_64 (tail/policy entries); this is the P-side class recorded above.
OTel: 14 verdicts, 2 accepted (was 1): tracepoint__sched_process_free passes
(context displacement); the two 'modified context pointer' refusals are gone;
custom__generic now ends in the scalar class; the four arena-base refusals
remain in this image (the rule is later). Raw runs: /var/tmp/kprog-tmp/packet/replay2.

## Replay at 6ecb944f6c (x86, 07:44-08:10Z)

Image bpf-benchmark/kprog:current ec7a49bad10b (07:39Z; its packaged
packet_bounds_ir.cpp equals 6ecb944f6c, so it carries 37c0b2625a, 167f1ee044
and the jiffies rule); guest tar regen-ec7a49b.image.tar (config c5f886545326),
4 vCPU, 16 GB, CPUs 0-7, one 10 s sample.

Cilium, 135 programs: 56 -> 73 accepted; packet refusals 27 (unchanged);
"invalid mem access 'scalar'" 52 -> 35. Flipped: tail_handle_snat_fwd_ipv4,
tail_ipv4_ct_egress, tail_ipv4_ct_ingress, tail_nodeport_rev_dnat_ipv4,
cil_lxc_policy (the jiffies group). Still refused: cil_from_host,
cil_from_netdev, cil_to_netdev (packet; their compare of the u8 config
threshold against len - data_len is not among the lowered predicates: the
generator lowers one predicate elsewhere in the entry and leaves
`w3 > w4` unguarded; the headlen operands reach it through register copies
(`r7 = r6; w4 = w7; w4 -= w2`)); tail_handle_ipv4_from_netdev
(a store to address 0 at the end of an entry, the P null-dereference path),
tail_nodeport_nat_ingress_ipv4, tail_ipv4_policy, tail_ipv4_to_endpoint,
tail_nodeport_nat_egress_ipv4, tail_handle_ipv4, tail_handle_ipv4_cont
(kernel pointer chains, P-side).
OTel, 14 programs: 2 -> 6 accepted. The four arena-base programs
(perf_unwind_native, hotspot, v8, dotnet) now pass; the rest are the scalar
group (5), the 568-byte frame, and perf_go_labels' unbounded index.
Raw runs: /var/tmp/kprog-tmp/packet/replay3.

## Threshold-first headlen guards; replay at cd2de36e2e (x86, 2026-12-01 09:57-10:05Z)

Cause of the 27 packet refusals (cil_from_host, cil_from_netdev, cil_to_netdev). The
guard `w3 > w4` is `icmp ugt i32 %threshold, %head` with %head = len - data_len
(112/116 fields through `$0 = $0` copies) and %threshold = the u8 config byte
widened: the config byte is the FIRST operand. The lowering in packet_bounds_ir.cpp
read operand 0 as the span, so it saw `and` as the span and dropped the compare.
Only compares written span-first (`head < threshold`) lowered; each entry lowered
one such predicate and left the rest. Rule (79c553fc4d): when only operand 1 is a
packet span, read the compare with the operands exchanged and the swapped
predicate (same values, same predicate); signed, equality and non-span compares
stay out. Lowered per entry before/after: cil_from_host 1/4, cil_from_netdev 1/4,
cil_to_netdev 1/2, tail_ipv4_policy 1/1. check_swapped_guards.py (204bbf7836): 15
synthetic cases (7 positive, 8 negative: signed, equality, wrong field, wrong
context, xdp, stale between reads and compare, unrelated operands) and the real B
of the three entries. The earlier suites (packet ends, register spans, dynamic
spans, config threshold, fixed reads, cb guards) pass unchanged.

Replay: image bpf-benchmark/kprog:current 2d279bde7f2c rebuilt from master
cd2de36e2e (contains 79c553fc4d; P stays the d29537538491 stage objects) under the
image lock, tar regen-cd2de36e2e.image.tar; 135 Cilium programs, 4 vCPU 16 GB on
CPUs 0-7, frozen entry, 1 sample of 10 s. Accepted 73 -> 100 of 135; packet
refusals 27 -> 0. Raw run corpus/results/x86_kvm_corpus_20261201_095718_327543.
Still refused (35, all P-side): tail_nodeport_nat_egress_ipv4 9,
tail_nodeport_nat_ingress_ipv4 9, tail_handle_ipv4_from_netdev 9, tail_ipv4_policy 2,
tail_ipv4_to_endpoint 2, tail_handle_ipv4 2, tail_handle_ipv4_cont 2.

tail_handle_ipv4_from_netdev (store to address 0, verifier insn 1582) is P's own
path, not a B artifact. P (bpf_host.native.o, 0xa2f1-0xa30e): `cmp WORD [r13+4],0;
je` guards the service slot count, then calls bpf_get_prandom_u32, reloads the count
(`movzx ecx,WORD [r13+4]`) and executes `xor edx,edx; div ecx` (a30e; same at a65a).
The count lives in a map value that can change across the call, so P divides by a
fresh unguarded load: #DE is reachable in P. B models it by the architectural-fault
arm (X86_SIM_L_ARCHITECTURAL_FAULT: `r0=0; *(u64*)(r0+0)=r0`), emitted by
X86_SIM_L_DIVIDE_FAULT at the `div`. Faithful to P; the finding is the post-call
reload of the count in Cilium's `% svc->count`. Superseded tars removed:
x86_64-kinsn-runtime.image.tar and regen-ec7a49b.image.tar (no process held them).
