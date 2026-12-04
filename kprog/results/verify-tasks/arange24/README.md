# Arm64 native copy cursor intervals

Named request: Tracee post-DtnFwf. Accepted/request count: 0/1 -> 0/1. Other applications and earlier accepted requests retain their existing records.

Candidate ce87e88375 restores the predecessor exit-only packed copy result and native iterator extent, with no opaque byte-value barrier. Candidate f2d494eced represents the cursor through its low twelve bits. Candidate 11e38ce963 uses remainder by 4095. Native numeric iterator positions satisfy 0 <= cursor < limit <= 4095, so both cursor expressions preserve every native position. Per-byte reads, fault outcomes, first-zero exit, prefix extent and packed result are preserved. Design sentence: I is a faithful translation of native semantics into the pointer types already checked by the verifier.

Each candidate passed 49,152 predecessor differential cases and 131,072 additional cases covering every bound 0..4095, unsigned address wrap, scalar low addresses, native read failures, choice sequencing, copied bytes, destination extent and packed result. The test sources and logs are retained here. Net production candidate diff (added/deleted/path): 12	8	kprog/formal/c/VerifierLoopShaping.h.

B at ce87e883759c8bdc48d36863b9ff6bd3ba34a551 was compared with its latest retained predecessor using bsame.py, reserved in the shared verdict index, loaded once, and indexed: refused at B29257, closest native block P0x2b10, generated line 30236. Processed 16777217 instructions; max_states_per_insn 204; total_states 1414966; peak_states 13600; stack depth 320. Raw B: /workspaces/kprog-raw/arange24/gen/arm64_qemu_corpus_19700101_000002_713901-post-DtnFwf/trusted_arm64.bpf.o.

B at f2d494eced46c59320e325623416fdbd88300cc1 was compared with its latest retained predecessor using bsame.py, reserved in the shared verdict index, loaded once, and indexed: refused at B25680, closest native block P0x20ec, generated line 23307. Processed 16777217 instructions; max_states_per_insn 167; total_states 1433410; peak_states 13622; stack depth 320. Raw B: /workspaces/kprog-raw/arange24/gen2/arm64_qemu_corpus_19700101_000002_713901-post-DtnFwf/trusted_arm64.bpf.o.

B at 11e38ce963c542f7b9485ec8d4b669ec8fb99cd1 was compared with its latest retained predecessor using bsame.py, reserved in the shared verdict index, loaded once, and indexed: refused at B25680, closest native block P0x20ec, generated line 23307. Processed 16777217 instructions; max_states_per_insn 167; total_states 1433410; peak_states 13622; stack depth 320. Raw B: /workspaces/kprog-raw/arange24/gen3/arm64_qemu_corpus_19700101_000002_713901-post-DtnFwf/trusted_arm64.bpf.o.

The verifier binary and map context match context.json. verification.json identifies the actual binary, reused guest harness, generator base and verification-source commit. The guest harness originated from the retained arange20 snapshot; its associated predecessor verification-tool commit was 508fd438b146880fc4b7de0b44b8087745cb7257. Spark image and native-link identities are retained in spark-identity.json.

No genuine semantic refusal in P has been established. The recorded refusals reached the existing stock processing limit of 16,777,216. No production change landed; candidate commits and their aggregate patch are retained.

Generation, actual loads and index additions completed. Every claim was released by its index addition. The task guest driver exited 0. P, checker, kernel, workload and performance paths have zero changes; no timing run occurred.

Candidate commits and patches are saved at /workspaces/kprog-raw/worktrees-saved/kprog-arange24-20261204T180648Z. Task worktree removed.
