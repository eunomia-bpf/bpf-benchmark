# Arm64 Tracee exploration limit: native copy-loop diagnosis

Task atrlimit22 closes the named join investigation for post-BYpc61 and
post-JKA8lH as P-side exploration-limit refusals. Both retained atrlimit21
loads refused at B121876 after 16,777,217 processed instructions, with stack
448, total_states 881736 and peak_states 3071. This session inspected those
records and their proof objects; it generated and loaded zero new B.
Production changes: zero.

| Application | Scope | Before accepted | After accepted |
|---|---|---:|---:|
| Tracee | post-BYpc61 | 0/1 | 0/1 |
| Tracee | post-JKA8lH | 0/1 | 0/1 |
| Tracee | accepted control post-1Pr8DN, retained verdict | 1/1 | 1/1 |
| Tracee | five-request exploration-limit group, retained scope | 1/5 | 1/5 |

Other applications were untested. These scoped retained counts are from
atrlimit21; this session produced no application census or timing results.

## Native instruction evidence

Each request has its own proof disassembly, BTF source mapping, refusal
excerpt and object hash in this directory. The three examined proof regions
have equal instruction bytes between the two requests, as recorded in
proof-region-sha256.json. Offsets name trusted_arm64.proof.o, rather than the
original request.native.o.

P0x4c40..0x4c4c restores x27 from [sp+40] and branches to P0x322c.
P0x322c compares w22 with 16384; P0x3234 branches to P0x4cd0 when unequal.
B71091..71095 implements that comparison and branch. Consequently the
B122413 jump to lower instruction B71089 is a common-exit layout edge;
it does not repeat the copy loop. P0x4cd0..0x4cec subtracts one from the path
offset, masks the store offset with 32767, writes '/' and the final zero byte,
and branches on the comparison with 28672. The refusal is reached here.

The actual data-dependent loop precedes that common exit. P0x4cb4..0x4cc4
extracts a loaded length, adds one, masks with 4095 and compares it with w22.
P0x5014 computes length-1. P0x5018..0x5034 compares the copy index with that
bound, loads a byte, stores it, increments the index and repeats while the
byte is nonzero. Both the bound exit and the byte-dependent exit exist in P.
B121905 is the bound comparison, B121907 maps to the native byte load,
and B121967 maps to P0x5034. The BTF mappings retain the macro text and PCs.

## Register and tag evidence

The retained checker tail contains 532 visits to B121905 in each log, with
indices 0..531. Of those visits, 531 contain full register/stack state dumps.
All 531 carry the same five packed tag words at fp-208..fp-240. The native
length range and source scalar range vary: the first length range is 2..4095,
then 3..4095, then 4..4095, while the copy index increases. The corresponding
source scalar bounds also change. loop-state-summary.json gives the counts
and four short scalar/tag samples per request, reproducible with
compact_states.py. These are counts within the retained log tail.

At the later restore join, B122378 reads the concrete packed tag word
0x6060b060b0b0000. B122382 shifts it to 0x6060b; B122385 takes the comparison
against 0xb0000000000 with both operands equal. B122399 again takes the same
concrete comparison. B122402 has R2=0, and B122410 writes zero to fp-320.
The restored x27 value comes from fp-16, a scalar with umin=1. Thus the named
join already produces a scalar value and clears its temporary tag; the
retained path shows no alternative tag state to merge there.

The diagnosis is P-side bounded, data-dependent copy exploration on this
refusal path. Changing the concrete restore tags at this join would not
remove P's varying byte values, index, length or source bounds. The checker
refusal remains recorded for each request with P frozen. The retained tail
does not account individually for every instruction in the 16,777,217 total;
this diagnosis does not claim that every possible compiler optimization has
been exhausted or that P is unsafe or nonterminating.

## Provenance and disposition

Retained generation base: 30640b4b47e7cc82609c06b7229a43f1b116558f plus
/workspaces/kprog-raw/atrlimit21/candidate.patch. Verification driver commit:
c6db3ef927932077af2c9cbe7b9507c483d222f9. Retained receipt: bf979f76b9bdfe1b7acdb2048ed5974c89c4d490.
Original compressed logs, guest identities and B remain under
/workspaces/kprog-raw/atrlimit21/. Diagnostic scripts and outputs remain under
/workspaces/kprog-raw/atrlimit22/.

Next: retain both refused verdicts and close this pair's named tag-join task.
The coordinator may select another unresolved request from the five-request
group. Start from this README, loop-state-summary.json, the per-request
copy/exit proof excerpts and the retained atrlimit21 logs if this
classification needs further investigation. No compiler or guest was started;
no task worktree was needed. Acceptance remains blocked by the stock
checker's exploration limit for these frozen native programs.
