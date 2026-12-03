# Arm64 Tracee copy-region control-flow diagnosis

This step maps the retained post-BYpc61 and post-JKA8lH refusals to native
control flow. Production changes landed: zero. Newly generated B: zero.
New stock-verifier loads: zero. The retained objects were inspected once;
source-only rendering supplied instruction-to-C mappings.

| Application | Scope | Before accepted | After accepted |
|---|---|---:|---:|
| Tracee | two retained requests, no new load | 0/2 | 0/2 |
| Tracee | five-request group, verdicts retained from atrlimit14 | 1/5 | 1/5 |

Other applications were untested; this step supplies no application census.
The retained logs both refuse at B120363 with 16777217 processed instructions,
stack depth 440, max_states_per_insn 17, total_states 830962 and peak_states
3096. Their original generation driver is
c6db3ef927932077af2c9cbe7b9507c483d222f9. Their generator base is
e0c678616dc8a1dcefbd5347e945d01896bc792e plus atrlimit14/candidate.patch.
No verification-tool code changed.

## Control-flow finding

For each request, P 0x50d0 branches to 0x4c48, which restores x27 from
[sp,#0x28] and branches at 0x4c4c to 0x322c. From 0x322c, P compares w22
with 0x4000 and selects 0x4cd0 or 0x3388. A native instruction-CFG traversal
finds no path from 0x4c48 back to 0x50d0 or 0x5018. Thus 0x50d0 -> 0x4c48
is a backward-address exit edge, not an outer-loop backedge.

C16973 is P 0x504c, ldr x8,[x8], on the separate path through
0x5040/0x5044/0x5048. Neither 0x504c nor the copy header 0x5018 can reach
the other. The dispatch physically adjacent to the refusal is outside the
copy loop. The CFG script treats external calls as returning to their
native fallthrough and stops at RET; both objects have zero unmodeled BR
instructions. It measures graph reachability, not verifier exploration.

The retained B follows B120350..120365 after the zero-byte copy exit and
jumps to B120690. It skips the physically adjacent C16973 dispatch block.
B120690..120731 implement the stack restore at P 0x4c48 and then leave
this region. The retained log begins at B120278 and contains only the
final excerpt; its displayed instruction counts are not a whole-run trace.

## Remaining translation question

The actual native byte loop is 0x5018..0x5034. Retained B120286 jumps back
to B120223. B120240..120277 contain the fault choice, source-provenance
alternatives and byte load; B120278..120285 store the byte and select the
zero-byte exit. The refusing state exits with copied count R7=1043 and
source-bound state spanning additional possible counts.

Generated C16913 offers ARM64_SIM_L_COPY_SCALAR8_INTO before the fallback
loop. The macro in arm64_sim_local_bpf.h:227 requires a compile-time-true
conjunction of bound <=4095, scalar source tag and map-value destination tag.
Neither retained object contains an arm64_sim_bpf_copy_scalar8 symbol;
each has only its entry as a global text symbol. Local block symbols remain
in the complete gzip-compressed symbol listings. The outlined route is absent in these B;
which conjunct prevented selection remains to be established. This step does
not classify the exploration limit as P-side.

Source-only rendering used b24be55200774f3bfff704c79176df4ab20eba54 plus the
saved two-line nonalias patch. render-base-difference.patch records the
50-line intervening halfword-lowering addition; it matched zero sites in
either rendered source. The selected C labels and line numbers agree with
the retained objects' debug-line excerpts. No compiler invocation or new
verifier result is claimed for the rendered C.

## Exact next step

Create a fresh task worktree. Start from post-BYpc61-b-copy-head.txt,
post-BYpc61-b-copy-loop.txt, both post-*-source-map.txt files, and
kprog/arm64/arm64_sim_local_bpf.h:209-245. Trace the optimized LLVM predicate
for the C16913 copy contract to establish whether the bound or either
provenance tag prevents outlining. Preserve the byte/fault behavior and
the native exits when simplifying B. Generate changed B for both requests
and load each once. If either gains, regenerate/load affected accepted
post-1Pr8DN before landing; obtain application counts from the census.

The blocker to a production landing remains the two exploration-limit
refusals. The completed diagnosis removes the supposed outer-loop premise
from the next task. Raw evidence is /workspaces/kprog-raw/atrlimit15/.
