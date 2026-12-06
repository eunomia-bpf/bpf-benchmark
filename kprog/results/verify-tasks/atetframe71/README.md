# Tetragon address-origin and sign-predicate evidence

The retained post-JJoagQ B at 5d8324c98e049a00ae456673f9b3b2c090f46cec has its indexed refusal at B33804: 702,715 processed instructions and a 504-byte frame. Its verification source is c65d03ba6587a59916d4e33853e8757c12664b10. A read-only index lookup returns the same completed load. This step performs zero generation, bsame comparison, claims and loads because it produces no changed B.

| Application | Scope | Accepted before | Accepted after |
| --- | --- | --- | --- |
| Tetragon | post-JJoagQ | 0/1 | 0/1 |
| Tetragon | retained frame group from atetframe69 | 0/16 | 0/16 |

Other applications have zero generation and loads. These are task-scope counts, with the earlier group count retained; application totals remain the coordinator census's responsibility.

The saved stack was restored in the task worktree as 91b6ec8aaf. This is a restoration of aa107a7731's production diff: kprog/verifier_shaping.py has 826 additions and 14 deletions, and the existing evidence-based freeze row adds one line. The candidate remains unlanded. This step adds instruction evidence and receipts, with zero new production edits.

P-origin.txt identifies H as the successful process_call_heap lookup result at P0x30, saved in x20 at P0x3c. P0x144 loads an argument offset and P0x148 masks it to d in [0,2047]. P0x14c and P0x150 form H+d+144. The two calls into filter_file_buf pass this address with delta=0 or delta=4; filter_file_buf forwards x1 to filter_file_type. P0x2fc8 reads length, and P0x2fd0/P0x2fd4 retain the path length<=4096. P0x2fd8 and P0x2fdc therefore form:

`x2 = (H + 152 + delta + d + length) mod 2^64`.

The relative interval is [152,6299], and the halfword's maximum exclusive end is 6301. The request's process_call_heap map-value size is 25632. This interval describes the identified access and establishes no whole-program verdict.

B-spill-predicates.txt records the corresponding retained B dataflow: B33792 reloads the pointer-bearing stack slot at r10-0x148, B33793 adds it to the zero-extended length, B33800 reloads another term, and B33801/B33802 complete the address. The indexed checker state at B33802 identifies the value as process_call_heap map-value, with fixed offset 152 and variable interval [0,6143]. B33803 copies the typed pointer. This concrete checker state covers the delta=0 branch; the P derivation covers both call sites.

P0x2fe0 PL equals `bit63(x2)==0`, and P0x2fe4 TBZ tests the same bit with no intervening x2 write. Along the PL fallthrough N=1, so the TBZ branch is untaken. The arithmetic analysis checks this identity in 32 cases. Twelve cases distinguish the full-address predicate from an offset-only predicate. The bases in these cases are arithmetic witnesses, not observed native allocations or claims about admitted target addresses.

The register is a union of pointer/x/w views. The map helper writes a typed pointer and the MAP_VALUE tag; register copies and spills retain pointer provenance. Materialization adds a numeric base for STACK and RETURN only. P's relocatable object and the recorded map shape identify H's helper origin and object bounds; neither supplies an independent scalar full-address binding for H. Copying H into another union view does not establish one. The analysis therefore establishes the address formula and the precise missing representation contract; it does not replace either predicate or classify P as semantically refused.

The task ends at its measured-cause condition. Exact next step: establish the target map-value address contract for H, including any address tags, and prove the high-bit predicate for H plus this bounded displacement. A full numeric shadow, if used, needs an equality invariant to H across the recorded spill/reload path. Use that proven value or predicate for both PL and TBZ, then generate post-JJoagQ from the task source, compare with retained B using bsame.py, and claim/load a different B once. Land on a named-request gain before proceeding to the other fourteen. The retained B's verdict stays with its source.

Raw evidence is in /workspaces/kprog-raw/atetframe71/. analyze.py reads existing artifacts and records the instruction checks, 32 arithmetic cases, hashes, request shape and retained index entry. It starts no background job. The restored worktree is saved and dropped; result.md names its saved path.
