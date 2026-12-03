# arm64 Tetragon B6501 arithmetic-path diagnosis

Source base: 06db981e15a9d209dec792d986a2909e8418a804.
Retained candidate source base: e32478ccfc636407a288294ed0fb049185f32852
plus /workspaces/kprog-raw/aloopexit8/candidate.patch.
Verification-tool commit used by the retained loads:
7af777daa2130dff6b77289e410a0e3e1cdbb473.
This step reads retained verifier evidence and native instruction bytes.
Production changes: 0 lines. New generations: 0. New loads: 0.

| Application scope | Before accepted | After retained accepted | New loads |
| --- | ---: | ---: | ---: |
| Tetragon 14 targets | 0/14 | 0/14 | 0 |
| Tetragon targets plus post-EeZd6b | 1/15 | 1/15 | 0 |
| Tetragon whole application | census-owned | census-owned | 0 |

The retained candidate loads of post-5sOQk2 and post-BvRFVA are refused
at B6501, processed=7153, stack=368: math between map_value pointer and
4294967168 is not allowed. The earlier target loads stop at B10693,
processed=16777217. The post-EeZd6b accepted control remains retained at
3538959 processed instructions. baseline-vlog.tsv and candidate-vlog.tsv
were produced first with coordinator/tools/vlog.py; no retained B was
loaded again.

## Value and condition-code path

Native ELF addresses use symbol base 0x87a0, so 0x9198 is P 0x9f8.
P-slices.txt records the native instruction evidence.

1. P 0x4ec loads w8 from [x29,#0x550]. P 0x4f0 subtracts 10 into
   w24; P 0x4f4 compares the original w8 against 9; P 0x4f8 stores
   w24; P 0x4fc takes the signed greater-than branch only for w8 > 9.
   For w8=9 this follows the error arm, writes -36 to the adjacent
   field, copies x25 to x23, and branches at P 0x50c to P 0x9f8.
2. B1769 reloads the matching process_call_heap field at value offset
   25616 (base 24256 + 1360) as an unconstrained u32. B1784's path
   selects R9=9. B1790 subtracts 10, leaving R9=0xffffffff;
   B1791 stores those low 32 bits. B1815 goes to B6059.
3. P 0x9f8 subs w8,w24,#127 sets C=1 for w24=0xffffffff.
   P 0xa00 csel w21,w24,w9,lo selects 127; P 0xa04
   csel w19,wzr,w8,lo selects the subtraction result 0xffffff80.
   Writing w19 zero-extends x19 to 4294967168. B6064-6066 and
   B6068-6070 implement those unsigned comparisons and values.
4. B6075 saves 0xffffff80 at fp-320. B6496 reloads it into R2;
   B6501 adds it to R6, a buffer_heap_map map-value pointer with
   value size 4352 and offset 4096. DWARF maps this to P 0xaf8,
   adds x2,x23,x19.

The inspected SUBS, CSEL and zero-extension values match the native ISA
on this path. The checker applies its ordinary map-pointer arithmetic
rule to this value. Altering that offset, sign-extending w19, clamping
it, or changing the condition would change P's behavior.

## Remaining cause boundary

P 0x3e0 previously stores 4096 to [x29,#0x550], matching B1414's store
to map value offset 25616. B1769 reloads this field with the full u32
range. preload-flow.txt also records the loop edge into this reload.
The next investigation is the map-field store/reload and alias history,
including intervening helper writes and loop iterations. A faithful
range-preserving change needs that history before forwarding a value.
The current evidence establishes the scalar path in B; it does not
establish that value 9 is feasible in P's complete execution. P-side
classification therefore remains open.

input-identity.tsv records independently computed native and metadata
SHA-256 values for every request. All 14 targets share both hashes;
post-EeZd6b has distinct inputs. The two candidate refusals are observed
loads; the other 12 targets keep their earlier B10693 results and their
candidate loads remain pending. Identity supports sharing this source
diagnosis and does not stand in for their individual load verdicts.

## Next step

Start with length-flow.txt, preload-flow.txt, offset-flow.txt and
P-slices.txt here, plus the retained full logs and candidate.patch in
/workspaces/kprog-raw/aloopexit8/. Trace the field at process_call_heap
value offset 25616 from P 0x3e0 to P 0x4ec, including helpers and the
loop. Inspect arm64_sim_local_bpf.h's map loads/stores and materialization
only after the alias and write history is established. Reapply the
inherited stack-scalar candidate in a new task worktree if needed.
After a justified generator change, generate and load all 14 targets
and post-EeZd6b once each, and land on accepted gain without accepted
loss. post-Z9ztjU remains the separate copy-loop problem.
