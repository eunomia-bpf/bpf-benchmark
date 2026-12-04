# Arm64 scalar-copy common store and native iterator extent

Named step: Tracee post-DtnFwf. Accepted/request count 0/1 before and 0/1 after. Other applications were not generated or loaded; earlier accepted requests keep their existing records.

Candidate 2b91121898 reapplies the predecessor scalar-copy exit representation. Candidate 7aecbf16d1 adds one empty compiler barrier on the byte value so recovered-read and zero paths use a common compiled store. Candidate ae3f1368b6 uses the proven native limit as the numeric iterator extent and retains the per-byte native prefix comparison. Each candidate preserves native byte reads, zero exits, destination extent and packed result. Design sentence: specialize the faithful interpreter to P and have the stock checker analyze B; represent observable native operations faithfully in a checkable form.

Each candidate passed 49,152 host differential cases covering every bound 0..4095, byte/first-zero and recovered-read choices, write extent, packed result and read-choice count. Net candidate production diff (inserted/deleted/path): 11	7	kprog/formal/c/VerifierLoopShaping.h. No test source was added to production.

B at 7aecbf16d1dba67949fbb043105666117ec32a7f was compared with its most recent retained predecessor using bsame.py, reserved in vindex, loaded once and indexed: refused at B27414, native block P0x25f4, generated line 26761. Processed 16777217 instructions; max_states_per_insn 138; total_states 1340505; peak_states 15939; stack depth 320. Raw B: /workspaces/kprog-raw/arange23/gen/arm64_qemu_corpus_19700101_000002_713901-post-DtnFwf/trusted_arm64.bpf.o.

B at ae3f1368b697198fe5ed6fe79fec8ff67350870b was compared with its most recent retained predecessor using bsame.py, reserved in vindex, loaded once and indexed: refused at B28831, native block P0x29b4, generated line 29319. Processed 16777217 instructions; max_states_per_insn 158; total_states 1396230; peak_states 16376; stack depth 320. Raw B: /workspaces/kprog-raw/arange23/gen2/arm64_qemu_corpus_19700101_000002_713901-post-DtnFwf/trusted_arm64.bpf.o.

Both distinct B remain refused at the stock processing limit. No P-side semantic refusal was established. The source proof objects, retained full compressed logs and mapping windows identify the input and native path without changing its verdict. No production change landed.

Verification-tool commit: 508fd438b146880fc4b7de0b44b8087745cb7257. context.json records the verify-b identity and map context. Spark1 image and native-link identities are retained in spark-identity.json. Initial guest setup stopped before verify-b execution with PermissionError because the transferred executable lacked execute mode; the task-local permission correction preceded the first actual load. Startup log: spark1:/home/yunwei37/kprog-verify/arange23/setup-guest.log. Both actual loads completed, their claims were released by vindex add, and the task guest driver exited 0.

P, standard checker, kernel and performance workloads have zero changes. No performance run occurred.

Candidate commits and patches saved at /workspaces/kprog-raw/worktrees-saved/kprog-arange23-20261204T174040Z. Task worktree removed.
