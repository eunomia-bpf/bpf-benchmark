# Continuation state

No production lowering landed. Named acceptance counts remain Tetragon 0/15 and Tracee 0/6. All 21 retained causes are recorded with instruction evidence, source-specific B and logs in retained-verdicts.tsv and the preceding arange34 evidence archive. There was no generation or load in this step.

New evidence: the final copy is a 28-instruction single-entry region. Exhaustive remaining-count/access-order modeling gives the same ordered 8/4/2/1-byte transactions for the absolute-offset representation. Syntactic live-out analysis finds x8/x9/x10/x11/x14 overwritten before use after the shared 0xcec exit. evidence.tar.xz contains both executable models and their exact JSON outputs.

Exact next step: in a new task worktree, restore the packing change 312d7e2761 and implement the copy-region lowering in kprog/verifier_shaping.py, using arm64_masked_ranges and arm64_counted_region_plan as integration points. Start with copy_reindex.py and region_contract.py in this receipt's evidence.tar.xz and arange34/source-interval.md. Match P 0xcbc-0xcc8 plus 0xd3c-0xd98 structurally, prove entry q=M+R from initialization 0x83c/0x840 and updates 0xb0c-0xb38, preserve the zero-length case, and retain native transaction widths/order. Complete the NZCV, tag/fault and destination-range obligations before generating B. Generate post-3JT6pR and post-7d0EC6 from that worktree, compare each B with its retained B using bsame.py, then claim/load each different B once. Land only after named acceptance gains and then cover the remaining still-refused requests.

Blocker: the equivalent arithmetic/access trace is established, but the control-flow/tag-integrated lowering and its source-relation proof have not been implemented. No acceptance gain is claimed.

Running generation PIDs: none. Guest PIDs: none. Outstanding claims: none.
