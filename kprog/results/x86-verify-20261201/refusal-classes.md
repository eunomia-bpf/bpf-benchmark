# x86 refusal classes, BCC and Tetragon, 2026-12-01

Data: BCC 25 verdicts (8 pass, 17 refused; original run and a regeneration on image 8e01cab36c4c, same 8/17 split), Tetragon 37 verdicts (0 pass, 37 refused; rerun table in `rerun-tetragon-tracee-katran/`, the Tetragon segment ended with one request still generating). Evidence: stock-verifier logs in `verdicts.json.gz` files, regenerated B sources `trusted_x86.bpf.c` and LLVM IR of BCC `tcp_v4_connect` (B compiled again in scratch with the packaged clang).
Side rule used: B-side = B loses a fact P has or cannot express what P does; P-side = P does something the eBPF program does not.

| # | Group | BCC | Tetragon | Side |
|---|---|---:|---:|---|
| 1 | dereference of modified ctx ptr | 14 | 7 | B |
| 2 | plain load from a scalar kernel pointer | 3 | 9 | P (rule of d29b5b8ead) |
| 3 | divide by zero faults in P | 0 | 1 | P |
| 4 | B frame above 512 bytes (write to R10 off -784..-1168) | 0 | 13 | B |
| 5 | unsupported-helper arm reachable (`call unknown#-1`) | 0 | 5 | B (probable) |
| 6 | llc stack limit | 0 | 1 | B |
| 7 | 65537 jumps too complex | 0 | 1 | B (loop form) |

## 1. Modified context pointer (B-side, 21)
Source construct: reading a ctx field with a constant offset, `PT_REGS_PARM1` (pt_regs +112, `di`), tracepoint args (+8, +16, +24, +30), `PT_REGS_RC`-style reads (+80, +88). eBPF has `r1 = *(u64 *)(r1 + 112)`.
Verifier line (BCC tcp_v4_connect, 2 insns): `0: (07) r1 += 112 ; R1=ctx(off=112)` then `1: (79) r1 = *(u64 *)(r1 +0)` then `dereference of modified ctx ptr R1 off=112 disallowed`. Same shape in Tetragon `tg_kp_bprm_comm` (`16: (07) r1 += 112`, `17: (79) r7 = *(u64 *)(r1 +0)`), `event_wake_up_n`, `event_exit_disable`, `generic_kprobe` x4.
Why: IR of the regenerated B has `%28 = add i64 (ptrtoint ctx), 112; inttoptr; asm "$0 = *(u64 *)($1 + 0)"`: the displacement is folded into the address and the asm load takes offset 0. Before d29b5b8ead the fixed-load path was a probe-read subprogram that formed the address inside its body; that commit replaced it with `kprog_x86_mem_load_fixed` (`kprog/formal/generated/x86_mem_access.h`, `(unsigned long)base + displacement` then `kprog_x86_mem_load`, asm offset 0). The ctx-aware form `X86_SIM_L_CTX_FIXED_LOAD` (x86_sim_local_bpf.h:1016, base-plus-displacement) is chosen only for tag ABI in `X86_SIM_L_FIXED_LOAD_RAW`; for these kprobe/tracepoint contexts the generated B reaches the plain fixed load. Which arm of the MOV_LOAD macro (x86_sim_local_bpf.h:1687 `default:` or the ABI_PTR_LOAD arm at 1662) is taken is not pinned down here.
P has `mov reg, [rdi+112]`: the fact (ctx base plus constant offset) exists in P and B loses it. Generator place: `kprog_x86_mem_load_fixed` / `X86_SIM_L_FIXED_LOAD_RAW`.

## 2. Plain load from a scalar pointer (P-side by the d29b5b8ead rule, 12)
BCC `block_rq_insert`, `block_rq_issue`, `block_rq_complete` (3); Tetragon `event_exit_acct` and `generic_kprobe` x8 (R4 at insn 213, R8 at insn 587).
Verifier lines: BCC `54: (79) r4 = *(u64 *)(r3 +0)` / `R3 invalid mem access 'scalar'`, guarded just before by `46: (65) if r3 s> 0xffffffff goto` and `48: (a5) if r3 < 0x1000 goto`; Tetragon `80: (61) r2 = *(u32 *)(r3 +0)` / `R3 invalid mem access 'scalar'`.
Construct: P's inlined kernel read (`kprog/x86/micro-prog/inline_probe.c`, `copy_from_kernel_nofault` semantics, address-range guard, exception-table fixup for every P load per `x86_load_sites` in native_link) where the source called `bpf_probe_read_kernel` or dereferenced a BTF pointer. After d29b5b8ead B models P's plain load with fault tolerance, and the stock verifier refuses a plain load from a scalar. Pointer provenance is also lost on the way (the saved `request` pointer is stored to and reloaded from the `.bss.kprog_stack` arena: `31: *(u64 *)(r8 +0) = r1` with R1=trusted_ptr_request, `44: r3 = *(u64 *)(r8 +0)` gives R3=scalar), which B-side tracking could keep, but with provenance lost the plain load is the faithful model of P. Finding about P: plain loads where the program had a fault-tolerant helper.

## 3. Divide by zero (P-side, 1)
Tetragon `execve_rate`: `179: (55) if r4 != 0x0 goto pc+3 ; R4=0`, then `180: (b7) r0 = 0`, `181: (7b) *(u64 *)(r0 +0) = r0`, `R0 invalid mem access 'scalar'`. Source: `vendor/bpf/tetragon/bpf/process/bpf_rate.h` lines 94, 112, 140 (`time / interval`, `... / interval`) with `interval` read from a map. eBPF defines division by zero as 0; x86 `div` raises #DE, and B models that fault as a store through address 0. P is faithful to x86 where the eBPF program has a defined result (same kind as the signed update_min). Confidence: medium, the native compile of this division was not inspected.

## 4. B frame above 512 bytes (B-side, 13)
Tetragon `execve_send` (`5: (7b) *(u64 *)(r10 -600) = r0` / `invalid write to stack R10 off=-600 size=8`) and 12 `generic_kprobe` variants (`1: (7b) *(u64 *)(r10 -1168) = r0`, -896, -784). The write is at insn 1 to 5 of B, an initializer of local state. P frames are 280 to 488 bytes (`X86_SIM_STACK_BYTES 488U`, 27 pointer cells); each stack word gets a ghost cell (`struct x86_sim_stack_value`, x86_sim_local_bpf.h:330, `X86_SIM_L_DECLARE_STACK_VALUES`), 16 bytes per cell kept in memory, so the B frame is about 2.4x the P frame and passes 512 once P uses more than about 200 bytes. llc runs with `-bpf-stack-size=4096`, which only lifts the compiler's check. B loses nothing P has; B needs a different cell storage (arena map or fewer cells). Generator place: stack value cells in x86_sim_local_bpf.h.

## 5. Unsupported helper arm (B-side probable, 5)
`generic_kprobe` x4 and `generic_retkprobe`: `3469: (85) call unknown#-1` / `invalid func unknown#-1` (retkprobe at 3040). Source of the call is the default arm `X86_SIM_L_UNSUPPORTED_HELPER()` (`__x86_sim_unsupported_helper`, x86_sim_local_bpf.h:3966, :4497) of the helper dispatch; every helper id in the program's call sites has a case in the switch (checked: tail_call, get_stackid, send_signal, probe_read_user, map_*, get_current_pid_tgid), so the arm stays reachable only where LLVM does not fold the dispatch. Not pinned to one call site; the next step is to read the helper id operand at that site in `trusted_x86.bpf.c`.

## 6. llc stack limit (B-side, 1)
Tetragon `event_execve`: B generation fails in `llc-18` with the compiler's BPF stack limit message; same cell storage as group 4 on the largest program (2806 insns, many cells).

## 7. Jump sequence too complex (B-side loop form, 1)
Tetragon `execve_map_update`: `48: (1d) if r8 == r1 goto pc+79` / `The sequence of 65537 jumps is too complex.` Source `bpf_execve_map_update.c`: `bpf_for(idx, 0, MAX_PIDS)` with MAX_PIDS 32768 (open-coded iterator, which the verifier prunes) and, for MICRO_NATIVE, a counted loop. B is a counted loop of 32768 iterations that the verifier walks one by one. The construct is the same; B needs an iterator or `bpf_loop` form.

## Not yet classified
Tracee (2 of 4 verdicts pass, 2 refusals in group 1) and Katran are still running; Tetragon has one request without verdict.
