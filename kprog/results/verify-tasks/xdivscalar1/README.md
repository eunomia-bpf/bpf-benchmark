# Division operand interval receipt

Generated the six named requests from master 18ea42918c0aed5e7ce8c59f1efaedb76e5c13ac. Five B compare identical to their newest indexed request B with bsame.py. post-a8QccF differs from its historical request B; claim returned the retained post-PuYq2a refusal for the identical canonical B and load context. Six generation successes, five same comparisons, one different comparison, six retained refusals, zero new loads. The source and checker remain unchanged. identity.json identifies generation and verification inputs; records.json retains comparison, context, indexed associations, source commit and checker windows.

| Application | Cohort accepted/refused before | After |
|---|---|---|
| Cilium | 0/5 | 0/5 |
| OTel | 0/1 | 0/1 |

These are named-cohort counts. The xcensus19 receipt records Cilium 59 accepted / 5 refused and OTel 12 accepted / 2 refused. This task makes no application-wide census update.

## P and B evidence

post-PuYq2a, post-a8QccF and post-jh6Quu: P0x929 checks the service count; P0x93a calls get_prandom; P0x93f reloads u16 at the service value plus 4 into ECX; P0x944 clears EDX; P0x946 divides by ECX. B1802 tests the reloaded low word; B1803 sets R0=0; B1804 stores through R0. At the branch, the checker permits the reloaded divisor interval 0..65535 and follows zero. The retained refusal is the architectural division-fault representation, rather than P using a division result as an address.

post-e5xyPj and post-m1VTfF: P0xdc1 calls get_prandom; P0xdc6 reloads u16 at the service value plus 4 into ECX; P0xdcb clears EDX; P0xdcd divides by ECX. B2052 tests the low word, B2053 sets R0=0, B2054 stores through R0. The reloaded divisor interval permits zero.

The Cilium recorded map is cilium_lb4_services_v2: HASH type 1, flags 128 (BPF_F_RDONLY_PROG), value size 12. The earlier count test and the division consume separate memory reads with a helper call between them. The current lowering retains both reads and does not carry a stable-memory fact from the first test to the second. BPF_F_RDONLY_PROG alone establishes the program access mode. A compiler correction that reuses the first read needs the concrete map object's update and alias contract. In the current kernel's kernel/bpf/hashtab.c, htab_map_update_elem normally allocates/replaces an element, while the BPF_F_LOCK branch at lines 1191..1205 can update in place when the map has a spin-lock BTF field. This session establishes no complete alias/update proof for the recorded native value, and makes no claim that a native zero-divisor execution was completed.

post-Odott1: P0xa74 loads the saved PC; P0xa7c subtracts iseq_encoded; P0xa81 loads ruby_procs value byte 35 into ESI; P0xa86..0xa8d selects the dividend high-word-nonzero branch; P0xa93 clears EDX; P0xa95 divides by RSI. B2892 permits dividend >= 2^32, B2894 follows divisor zero, B2895 sets R0=0, B2896 stores through R0. ruby_tracer.ebpf.c:194 divides by rubyinfo->size_of_value; the subsequent range test checks the quotient. The selected native window has no divisor-nonzero condition. The map is type 1, value size 40, flags 0. Earlier incoming-state reachability remains a separate proof obligation; the local window alone is not a complete native input witness.

X86_SIM_L_DIVIDE_FAULT maps to X86_SIM_L_ARCHITECTURAL_FAULT in kprog/x86/x86_sim_local_bpf.h:3020. The DIV32 implementation at lines 3625..3630 retains zero-divisor and quotient-overflow faults. No fact established by the inspected P windows justifies deleting those fault paths. c92f6a1e0d's split high-word conjunction does not establish nonzero for a later memory reload or an unchecked map byte. Each *-evidence.txt records the selected P division and the checker window with R0=0.

## Outcome

The six current B have retained refusals associated with their exact B/context identities. No production patch was made. A complete source invariant supporting a faithful compiler correction remains unestablished. Raw generation, comparison and context records are under /workspaces/kprog-raw/xdivscalar1. Production LOC delta: 0; test LOC delta: 0. The receipt records measured generation and retained observations.
