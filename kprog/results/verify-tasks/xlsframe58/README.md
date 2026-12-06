Tracee request `post-LSEu4v`: before 0 accepted / 1 refused; after 0 accepted / 1 refused. This receipt covers one request. Production changes, generation, changed B, comparisons, claims, loads and landings: zero. The retained xlsframe43 B at verification source `7a8d11b55502d451e10b9d29558e1a1c09f3d059` keeps its refusal at B139065 after 9434 processed instructions. `retained-instruction.json` preserves that instruction evidence.

The %1004 batch

`expand-pairs.py` independently reconstructs all 41 private read frontiers from P, with zero escaping cell uses or missing reaching pairs. Its 1934 paired payload/tag last stores agree exactly with the predecessor tables. The 93 original scalar leaves expand into 3905 guarded leaf/pair cases. Of the 1934 distinct read/pair cases, 1324 have constant payloads, 561 have phi payloads, 41 have the %1301 map-result payload and 8 have an inttoptr payload operation. Each original external demanded tag, demand, volatile payload read identity and observed packed-tag read remain attached to the original frontier node. The paired tag at the private read is retained separately; it is not equated to an external constant tag.

Every one of the 51 C guard routes retains all 1934 pairs under its necessary incoming-edge and source-reachability constraints. The complete C guard list remains in the compressed evidence. These necessary constraints close 0 original obligations: 93 batch obligations and 2347 total scalar obligations remain open. Scalar branch feasibility, complete A-prefix guards and the remaining C last-store guards stay open. No source replacement or interval bound follows from this expansion. `check-witnesses.py` checks all 1934 store-to-read witnesses in source order, with zero failures; its tag-write coverage limitation is recorded in `witness-checks.json`.

Per-function frame and definition inventory

`measure-frames.py` reads the retained ELF function symbols and direct frame references. Entry `trusted_x86_x86_sim_xdp` has 728095 instruction slots and a 464-byte frame rounded to 480. Helper `x86_sim_bpf_copy_scalar8_iter` has 44 instruction slots and a 16-byte frame rounded to 32. Their rounded combined frame is 512 bytes. The entry has 57 distinct direct frame offsets. Its deepest offset, -464, contains five register0 save/restore pairs:

| Save B | Restore B | Reaching register0 definitions | Subsequent register0 use sites |
| --- | --- | --- | --- |
| 207108 | 207118 | 11 | 9 |
| 209229 | 209238 | 17 | 5 |
| 212923 | 212933 | 29 | 3 |
| 216837 | 216846 | 7 | 4 |
| 217473 | 217483 | 3 | 1 |

All five pairs lie within individual basic blocks. CFG tracing finds a subsequent use for each restored value; removing a save as dead is not established. The entry has zero frame offsets whose stores all reconstruct to one identical local expression. Root stability and indirect stack aliases remain open. The helper byte at -9 has an immediate initializer and an address passed to a read helper, so that initializer does not justify replacing its later loads. `frame-definitions.json.gz` indexes direct frame stores, loads, local expressions and frame-address definitions; `deepest-trace.json` retains the complete definition/use sites.

A smaller-frame candidate

The deepest scratch pairs come from packed-tag read/modify/write operations. `prove-byte-store.py` proves by 64-bit bit-vector inequivalence queries that storing the low source byte directly at its little-endian byte offset produces exactly the same word as the existing mask-and-insert sequence, for all words and all 32-bit source values, at all eight byte positions. All eight queries return unsat. This proves the memory-value identity only. The candidate retains the original observations and word initialization. Removing the -464 scratch allocation could leave a 448-byte entry frame and a 480-byte rounded chain; those candidate sizes are estimates, not measured results. No rewrite has been applied.

The retained final MIR `/workspaces/kprog-raw/xlsframe43/packed-tags/final.mir.gz` and the predecessor MIR `/workspaces/kprog-raw/xlsframe34/fix/trusted_x86.bpf.before.mir.gz` are absent. The xlsframe43 evidence archive contains the experiment scripts, without the MIR. The instruction inventory and this algebraic proof are therefore the completed measured-cause step. The existing B139065 pointer/scalar mismatch also remains open.

Exact next step: regenerate the missing MIR in a fresh task worktree, restoring the xlsframe43 register4/register6 proof-backed layout with the archived experiment scripts. Apply the direct-byte packed-tag store lowering before the stock checker, preserve initialization and every original volatile observation, and measure the actual allocated frame. Generate from that worktree, compare with the retained xlsframe43 B using bsame.py, then claim and load each different B once. Record its verdict and integrate/land only on a named-request gain. For the source proof, expand the 561 phi-payload pair cases and the 41 %1301 cases under the complete A-prefix and all 51 C guards; 2347 original scalar obligations remain open.

No task background process or pending claim remains. Pre-existing searches are recorded in `processes.txt`: PID 98128 writes `/workspaces/kprog-raw/xlsframe51/frontier-paths.json`; PIDs 409053, 409054, 409055, 409056 and 410527 write `/workspaces/kprog-raw/xlsframe56/frontier-C.json` for C=-88,-80,-224,-192,-172. Their next checkpoints follow their current refinement; remaining finish times are unmeasured. Their source graph and solver environment remain in place. Raw task evidence is `/workspaces/kprog-raw/xlsframe58/`.
