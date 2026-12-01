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
