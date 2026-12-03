# arm64 Tetragon map-field write-history diagnosis

Source snapshot: 54ca400e357875d022a7a5cfdf772ab063464de7.
Retained candidate: e32478ccfc636407a288294ed0fb049185f32852 plus
/workspaces/kprog-raw/aloopexit8/candidate.patch.
Retained verification-tool commit: 7af777daa2130dff6b77289e410a0e3e1cdbb473.
Production changes: 0 lines. New B generations: 0. New loads: 0.

| Application scope | Before accepted | After retained accepted | New loads |
| --- | ---: | ---: | ---: |
| Tetragon 14 targets | 0/14 | 0/14 | 0 |
| Tetragon targets plus post-EeZd6b | 1/15 | 1/15 | 0 |
| Tetragon whole application | census-owned | census-owned | 0 |

baseline-vlog.tsv and candidate-vlog.tsv contain one-line summaries from
coordinator/tools/vlog.py. The 14 retained baseline refusals stop at B10693
with 16777217 processed instructions. post-EeZd6b remains accepted with
3538959 processed instructions. The two retained candidate loads,
post-5sOQk2 and post-BvRFVA, stop at B6501 with 7153 processed instructions:
math between map_value pointer and 4294967168 is not allowed.
The other 12 requests have no retained candidate load in this step.

## Write history of process_call_heap value offset 25616

The complete native function was scanned for control-flow predecessors.
native-flow.py constructs direct branch/fallthrough edges, treats external
helper calls as returning to the next instruction, and checks for indirect
branches. There are zero BR/BLR instructions. native-flow.txt records:

- P 0x3e0 dominates the P 0x4ec reload from function entry.
- The paths from that store to the reload contain 65 instructions and form
  an acyclic region. Only P 0x3dc enters the region, at P 0x3e0.
- The two incoming branches to P 0x4ec are P 0x4bc and P 0x4d8.
  Later P loop writes do not feed this reload in the native CFG.
- P 0x3e0 stores w8=4096 to [x29,#0x550]. P 0x40 originally forms
  x29=process_call_heap+24256. The inspected region does not redefine x29.
- Every subsequent direct store before P 0x4ec is to an independent native
  stack slot at sp+0x50 or sp+0x58. No store overlaps the map field.
- ELF relocations resolve P 0x3e4 to bpf_get_current_task. P 0x414,
  P 0x464, P 0x49c and P 0x4cc call bpf_probe_read_user with size 8 and
  stack destinations sp+0x50, sp+0x58, sp+0x60 and sp+0x60 respectively.
  These destination ranges do not overlap process_call_heap.

P-initial-field.txt preserves all 78 instructions from P 0x3d8 through
P 0x50c with helper relocations. map-shape.json records map_type=6,
key_size=4, value_size=25632, max_entries=1, map_flags=0.
This establishes the intra-invocation write history: the initialized
4096 is the reaching value for the first reload under the listed helper
write effects. The B1769 value 9 is not explained by an intervening P
store or by a native loop returning to P 0x4ec. No P-side safety defect is
established by the retained B6501 path. Map-memory observations remain a
separate semantic obligation for any proposed forwarding transformation.

B-slices.txt records the matching B1414 store, B1769 unrestricted u32
reload, B1790 subtraction and B6501 refusal site. B1821 and B2640 jump
backwards in generated instruction layout; that alone does not establish
a corresponding loop in P. The native CFG above resolves that ambiguity.

input-identity.tsv contains freshly computed native and metadata digests
for all 15 requests. The 14 target inputs share both digests. Their common
native diagnosis does not replace individual load verdicts.

## Exact next step

Implement faithful scalar-range preservation for the established fixed
map-field store/reload before extending it to later writes. Start with
ARM64_SIM_L_MEM_READ_DISPATCH_INTO and ARM64_SIM_L_MEM_WRITE_AT in
kprog/arm64/arm64_sim_local_bpf.h (snapshot lines 1458 and 1645), and the
external-memory alias representation in
kprog/arm64/micro-prog/arm64_abi.py. Preserve architectural map writes and
the memory/helper alias effects; use this CFG evidence rather than a
hardcoded replacement of the field or the value 4096. The implementation
must justify preserving the scalar across the listed helper calls.

The inherited stack-scalar candidate remains in
/workspaces/kprog-raw/aloopexit8/candidate.patch. Apply it only in the next
task worktree if needed. After a justified generator change, generate new
B for the 14 targets plus post-EeZd6b and load each once with the stock
verifier. Land on accepted gain with nothing accepted among them lost.
The coordinator census supplies application-wide counts. post-Z9ztjU
remains the separate copy-loop step.

This session ends after the write-history diagnosis. Range-preserving
lowering and its new per-program loads remain outstanding. Raw evidence:
/workspaces/kprog-raw/aloopexit10/. No guest or background job was started.
