# Run 11 (image 83f826c39859): where native arm64 code does more than the design calls for

Receipts only: per-program counters (program-counters.tsv, ranked-programs.tsv), run-11 P rebuilt from master with the run-11 flag set
(only difference to today's flags: no `-march=armv8-a+lse`; sizes equal to the run-11 symbols: sys_exit 0x2ec, cil_from_container 0x6b0, balancer_ingress 0x1bc4),
installed/JIT lengths from the load-info lines, kernel and native-link source. No JIT instruction dump exists in the receipts; JIT behaviour is taken from its source rules and jited_len.

## Measured shape
| App | per call eBPF / native ns | ratio | gap ns | where |
|---|---|---|---|---|
| BCC | 94.55 / 103.10 | 0.917 | 8.55 | sys_exit 7.60 (89%), sys_enter 0.31, tracepoint__sys 0.17, fentry_vfs_open 0.11, sched_wakeup 0.08 |
| Cilium | 1036.8 / 1082.1 | 0.958 | 45.3 | cil_from_container, inclusive of its tail-called programs |
| Katran | 178.8 / 186.8 | 0.957 | 7.97 | balancer_ingress |

Program-level pairs (JIT bytes / native installed bytes, ns eBPF -> native): BCC sys_enter 184/224, 102.6 -> 103.3; sys_exit 544/504, 76.1 -> 93.5;
tracepoint__sys 224/216 and 552/488, 95.8 -> 98.5 and 268.0 -> 275.3; fentry_vfs_open 88/160, 26.7 -> 32.9; sched_wakeup 192/216, 115.3 -> 120.8;
sched_switch 1160/1112, 156.5 -> 142.7 (native faster); Cilium 1392/952; Katran 14456/9952.
Native code is smaller than the JIT in every large program, so instruction count is not the cause.

## Findings, ranked by share of the per-call gap
1. **Acquire/release exclusive-pair atomics where the JIT emits a relaxed STADD** (BCC sys_exit, Cilium conntrack/policy counters).
   - Evidence: run-11 sys_exit P `ldaxr x8,[x19]; add; stlxr w9; cbnz` at 0x140 (count) and 0x2c8 (latency); the BPF source is `lock *(u64 *)(r7+0) += r1`
     (no fetch), which the arm64 JIT turns into STADD when the CPU has LSE (the Spark guests report LSE). sys_enter, which has no atomic and the same frame and calls,
     differs by 0.31 ns in total, so the 17.4 ns of sys_exit sits in its atomic. fentry_vfs_open (one relaxed `ldxr/stxr`, +6.2 ns including 72 extra frame bytes)
     shows the unordered exclusive pair costs about a third of the ordered one.
     Cilium: bpf_lxc.native.o has ldaxr/stlxr loops in tail_handle_ipv4 (2), tail_handle_ipv4_cont (4), tail_ipv4_ct_egress (6), tail_ipv4_policy (4),
     tail_ipv4_to_endpoint (4), tail_ipv4_ct_ingress (4) and cil_lxc_policy (4); the sources are conntrack.h:377-378 (entry packets/bytes) and policy.h:153-154
     (policy packets/bytes), four shared-counter updates on the established-flow path, inside the inclusive time of cil_from_container.
   - Share (estimate): BCC 85-89% of 8.55 ns; Cilium 45-100% of 45 ns (four updates at 5-17 ns each, from the two BCC measurements); Katran 0 (no exclusive instruction in balancer_ingress).
   - Current root: changed in part. P is built with +lse and carries `ldaddal` at the same sites (sys_exit 2, bpf_lxc 10 functions); the retry loop and exclusive monitor are gone,
     acquire+release ordering remains (relaxed sites such as fentry_vfs_open became plain `ldadd`). The JIT's STADD is relaxed.
   - Removal route: header. In vendor/bpf/native_compat.h, under `__aarch64__`, map `__sync_fetch_and_add` to `__atomic_fetch_add(..., __ATOMIC_RELAXED)`; clang 18 then emits `ldadd` (checked offline with a four-function probe: seq_cst gives ldaddal, relaxed gives ldadd).
     A grep over the six apps' BPF sources finds no use of the returned value (cilium 9 sites, bcc 41, tetragon 1, tracee 2, otel 1, katran 0), which is the BPF xadd meaning;
     the rule would be limited to that no-result form. Not implemented here: it changes atomic ordering for all apps and needs the arm64 measurement below.
2. **Fixed 80-byte entry frame (five STP/LDP pairs) in tiny programs** (BCC fentry_vfs_open 160 B vs 88 B JIT; sys_enter 224 vs 184).
   Share: at most 0.3 ns for programs that make three calls (sys_enter), about 1-2 ns of the 6.2 ns in fentry_vfs_open, <1% of the Cilium and Katran gaps. Current root: no change (kernel-side trim, C1/C4, outside this root).
3. **Helper calls as constant-address + BLR instead of BL** (every helper call; sys_exit 4, Cilium path about 40, Katran about 25).
   Evidence: `mov x10,#imm64 (1-4 words); blr x10` in the ARM rewrite (main.rs arm64_helper_call_sequence). sys_enter's total 0.31 ns over three calls bounds it at about 0.1 ns per call:
   Cilium at most 4 ns (9% of the gap), Katran at most 2.5 ns (30%), BCC about 0.3 ns. Current root: no change. The C3 direct-BL form was withdrawn in the third root because the loader
   forwards no ARM relocation kind; restoring it needs a loader change.
4. **Lookup paths are not an extra layer.** Hash lookups call `__htab_map_lookup_elem` directly (the loader falls back to it because the kernel has no kprog_htab_elem_k* symbols; the JIT calls htab_map_lookup_elem, which wraps it)
   and add the key offset inline; array and per-CPU array lookups are inline (bounds compare, add, `mrs tpidr_el1`); tail calls are the JIT's sequence (bounds, count in [x26], pointer load, jump). Current root: unchanged, matches the design.
5. **x26, stack protector, PLT/veneers, alignment**: x26 is the JIT's own tail-call counter register, `-fno-stack-protector` is set, calls bind to absolute kernel addresses (no PLT/veneer),
   and the only padding is four NOPs before each exclusive loop (under 1 ns). No share.

## Residual and noise
- Katran has no atomic and no layer with a share above 2.5 ns, so 5-6 ns of its 7.97 ns is unattributed. Its ratio over runs 5-11 is 0.957, 0.932, 0.954, 0.993, 1.001, 0.975, 0.957
  (mean 0.967, sd 0.024, about 4.5 ns), so the run-11 gap is inside the run-to-run spread.
- Cilium's two from-container instances differ by 186 ns (eBPF 942.8 / 1129.4) and 70 ns (native 1117.5 / 1047.8) within one run, larger than the 45 ns gap; instance pairing is not established.
- BCC ratio over runs 5-11: 0.952, 0.938, 0.956, 0.971, 0.905, 0.959, 0.917: the sub-1 result is persistent and matches the sys_exit atomic.

## What to change next
1. Measure the root as built (LSE, ordered): one arm64 BCC and one Cilium timing; the BCC sys_exit and Cilium rows say how much of finding 1 the ordering still holds.
2. If ordering remains, apply the relaxed `__sync_fetch_and_add` header rule for arm64 and rerun the same two apps.
3. Then, only if Cilium/Katran stay below 1, forward kinds 2/3 in the loader for direct BL calls.
