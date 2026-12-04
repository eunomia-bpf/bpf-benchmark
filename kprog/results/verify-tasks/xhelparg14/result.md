# Continuation

The named round9 step finished. Post-ByqAD8 is accepted with newly generated B from unchanged source fc1c506f7228f32c1619bd483994c2153c601a00. No production patch is needed for that acceptance. The rebuilt shared verifier binary and all candidate results are recorded in README.md. Retained cohort counts: Tracee 13/20 -> 14/20, Tetragon 0/2 -> 0/2. Post-q9evfW is accepted in the round9 first load at 106,697 processed instructions.

Exact next step: incorporate the unmodified-source post-ByqAD8 equality and accepted verdict into the coordinator census using evidence/baseline11/lookup.json and context.json, and /workspaces/kprog-raw/xhelparg14/baseline11/gen/x86_kvm_corpus_20261201_143829_608812-post-ByqAD8/trusted_x86.bpf.o. Its canonical B digest is 275364f019c426d96cea166880801b391f37af5e4dc7a767384b6dd6e832cb5e. Keep the round10 verifier result without a load when B is identical.

The fresh-source stack blockers for post-GGEWu5, post-O6Ccyo and post-q5UtGl exist in the unmodified base: 608, 800 and 696 bytes. Start their frame-allocation work from evidence/baseline10/frame-origins.txt, mir-frames.json and the corresponding raw baseline10/gen B objects; kprog/verifier_shaping.py pass 3 and kprog/x86/packet_bounds_ir.cpp are the source entry points. These are B-side compiler-spill issues. No P-side refusal is established.

Copyhelper owns post-O6Ccyo, post-LfbSoQ, post-3EJcuD, post-dn41Tr, post-fg2gAp, post-vGBOlO, post-rgPk8n, post-2m5FnS and post-FThtYp. Its source entry points are kprog/verifier_shaping.py pass 4 and kprog/formal/c/VerifierLoopShaping.h; the map-loop instruction evidence is in evidence/map-source.txt. Use their existing logs and the verdict index.

No generation or load job remains running. There are no pending PIDs or expected finish times. The task worktree is dropped; its candidate patches and first-load receipts are retained on the PVC and in this receipt.
