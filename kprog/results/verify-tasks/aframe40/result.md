# Result

## Counts and per-request results

Counts describe the retained named cohort; application-wide counts come from the coordinator census.

| Application | Before accepted | After accepted |
| --- | --- | --- |
| Tetragon | 0/33 | 0/33 |
| Tracee | 5/25 | 5/25 |

post-NseALb, post-RMTm3H, post-Rs1pDZ, post-bVURI0 and post-nTe0IC each retained acceptance. Executable sections, relocations, maps/data and BTF types matched their retained B; no load was made for those five. post-NseALb was also generated at 79827fcf31 and kept its indexed acceptance (batch-042).

post-TNNfTY B at gen-copy keeps its refusal at B55045: processed 16,777,217 instructions, stack 504 B (batch-020). B at 1c30813047 keeps its separate batch-039 load-error record. B at 79827fcf31 differs from the retained B and was claimed and loaded once in batch-040. Its loader ended with -9; guest.log records the guest memory handler ending process 513 at guest time 1233.494568. No checker verdict was produced. Index claim c3112d0d7f81461dd83da896db9b17ed8444a996fdd736654ec3e0f20a6e85ee stays reserved. This is a resource blocker, not a P-side semantic refusal.

Native proof objects for gen-copy and gen-chunks39c are byte-identical: SHA-256 366b9816b9d19b4f1830d77db2e2bc6647c7108e94c154b876f6fe6bd39e9ea4. The loop-equivalence check covered all 4096 incoming counts: ordered eight-byte accesses, final counter, lookahead and comparison operands agree. Unknown count, wrapping count and external entry retain the original representation. Verification code used commit 2bd897813666ac8b475ef08c9d874681cc8c03e8 and retained verify-b29.

## Saved production commits

No production commit landed this session. Ten existing commits contain 103 additions and 16 deletions across three production files:

- eb0610eac3 Expand fixed short arm64 zero fills into direct stores
- 03bc42bd47 Retain proven arm64 fill bounds in numeric byte iterators
- 32d51b73b2 Use folded SSA range proofs for arm64 fill iterators
- 141cca9c5e Select arm64 fill iterators from native dataflow bounds
- fc2893d4b0 Visit covered arm64 stack tag words directly
- 7c03822244 Keep tag traversal edit within its macro
- 6224961308 Retain proven arm64 copy counts in numeric byte iteration
- eb9d6f21e3 Represent proven arm64 chunk copies with numeric iteration
- 1c30813047 Retain local labels inside arm64 chunk iteration
- 79827fcf31 Compute arm64 chunk-copy exit state after iteration

wt.sh drop aframe37 saved all ten numbered patches in /workspaces/kprog-raw/worktrees-saved/kprog-aframe37-20261204T071141Z/ and removed the worktree. The empty uncommitted.patch records no tracked uncommitted changes. Raw records remain in /workspaces/kprog-raw/aframe37/.

## Exact next step

Continue post-TNNfTY auxiliary read-set reduction in a fresh task worktree using the saved ten-patch series. Start at kprog/arm64/micro-prog/arm64_abi.py collect_layout/remember_read, kprog/arm64/micro-prog/generate_micro_sim_proofs.py per-operation READ/WRITE bindings, and kprog/verifier_shaping.py append_bounded_copy. Retained B55045 maps to generated C line 33256, a dynamic auxiliary-cell selection sequence. Source facts are in /workspaces/kprog-raw/aframe37/inline-copy-facts.json; the native chunk loop starts at 0x2f10 with incoming W1 maximum 4095. inspect-copy-facts.py and check-chunks39.py in that raw directory recover the source facts and semantic checks. Preserve exact native accesses and final state while reducing the auxiliary representatives each operation can read.

Latest B: /workspaces/kprog-raw/aframe37/gen-chunks39c/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o. Its request context is in contexts/. Compare future B against retained B and consult the index before each first load. Batch-039 and batch-040 objects already have reserved keys and must not be reloaded. Five accepted controls and their B paths are in controls-manifest.json. Land on a named acceptance gain with those five preserved. Other Tracee frame requests post-3JT6pR and post-7Jk1zZ keep their refusals in prior-chunks39.json.

All host generation jobs had ended. The guest shut down gracefully after batch-040; /home/yunwei37/kprog-verify/aframe37/driver.rc on spark1 is 0. No generation or load remains pending.
