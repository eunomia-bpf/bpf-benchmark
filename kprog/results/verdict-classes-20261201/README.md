# arm64 B refusals 'invalid func unknown#-1' (coordinator, 2026-12-01)

Source: the kprog-verdict lines with verifier logs in arm64 check 4 (raw /workspaces/kprog-raw/perf/arm64-offstack-20261130/spark-check-20261130/*-check4; large shim logs gzip -9, ledger gzip-shim-logs-20261201.tsv). 16 verdicts, all 'invalid func unknown#-1'.

`call -1` in B is the simulator's own rejection marker, not a missing symbol: kprog/arm64/arm64_sim_local_bpf.h defines ARM64_SIM_L_UNSUPPORTED_OPCODE() as `asm volatile("call -1")` for BPF builds ("A reachable invalid instruction or PC rejects verification before execution"), and ARM64_SIM_L_REJECT_PC() reuses it. The stock verifier rejects B whenever that marker is reachable on some path it explores.

Two patterns (last verifier instructions before the marker):

| count | apps | pattern | reading |
|---|---|---|---|
| 13 | Tetragon 12 (sources 359, 372, ...), BCC 1 (source 187, whose tag byte is 9 and whose last step is the same dispatch on an unknown r1 == 0x10) | `r1 = *(u64 *)(r10 -224)` (scalar) ; `if r1 == 0xe8 goto` ; `if r1 == 0x114 goto` ; `goto` -> marker | return-target dispatch: the selector is a native return address (two return sites of one local function) that was saved to and reloaded from the simulated native stack, which lives off the BPF stack, so the verifier sees an unknown scalar and the invalid-PC default is reachable |
| 3 | Tracee (sources 264, 302, ...) | `w2 &= 255` (a known constant, 0) ; `if w2 != 0xa goto` -> marker | tag check: the simulator state byte that carries the operand's kind holds 0 where the operation requires kind 0xa, so the marker is taken on the only path; the operand's provenance was lost before this instruction (same family as x86's "invalid mem access 'scalar'") |

What each needs (general rules, no per-program setting):
- Pattern A: keep the return-address value visible to the verifier from the call to the matching return when the native code saves and restores LR through its own stack frame (the saved-LR slot's value at the return is a member of the call sites' set that the generator already knows), with the soundness argument for writes that alias that slot; check against the C1/C4 frame changes (aa078ade1d, 9cd68c247e).
- Pattern B: find, per program, which instruction drops the tag that 0xa denotes and carry the provenance through it.

## Pattern B cause and change (coordinator, 2026-12-01T03:4xZ)

- Names, read from the BPF_PROG_LOAD line before each verdict (the verdict line follows its own program's load; the `replaced prog=` line before it belongs to the previous program): source 264 `sys_dup_exit_tail`, 302 `syscall__accept4`, 354 one of `trace_security_socket_{accept,listen,setsockopt}`.
- All three inline Tracee's `get_unix_sock_addr` (pkg/ebpf/c/common/network.h): `int len = addr->len; len -= offsetof(struct sockaddr_un, sun_path); update_min(len, UNIX_PATH_MAX); bpf_core_read(&sockaddr.sun_path, len, ...)`.
- Tracee's `update_min` is BPF inline asm, an unsigned register compare, so a negative `len` takes the cap 108. The native `MICRO_NATIVE` branch is a signed C compare (`cmp w9, #0x6c; csel w2, w9, w10, lt`), so a negative `len` reaches the copy as 0xfffffffe bytes.
- B follows P: the verifier sees the copy length as 0..0xffffffff, the copy loop at sp+66 runs over the saved LR slot at sp+200 and clears its RETURN tag (tag byte 10 written in the prologue, 0 at the epilogue), and the final `ret` takes the marker. The verifier refusal is a correct reading of P.
- Change f4477d133f: `vendor/bpf/native_compat.h` predefines `update_min` for arm64 with the unsigned meaning. Arm64 Tracee object: `csel lt` becomes `csel lo`; 5 of 173 functions change (the three programs plus `trace_security_socket_{listen,setsockopt}` / `accept`), each 4-8 bytes smaller. x86 stays on d29537538491.
- Verdicts with the change come from the next arm64 check.
