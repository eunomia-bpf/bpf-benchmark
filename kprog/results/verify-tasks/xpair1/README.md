# xpair1 / xpair2: x86 frame and guarded-sum candidate verdicts

The continuation reused the completed generation at candidate `008a123d4897e0f10999e73f7c4df3335514bdac`. It generated zero additional objects. Both candidate objects differed from their retained objects under the canonical comparison. Each claim returned 1 (reserved), each changed object received one stock-checker load, and each verdict was durably added to the shared index. Neither request has a retained acceptance.

| Request | Application | Before | Candidate verdict | First refusal | Processed | Actual loads |
| --- | --- | --- | --- | --- | --- | --- |
| post-jFjsww | Tracee | refused | refused | B1 | 2 | 1 |
| post-8wjan3 | Tracee | refused | refused | B72832 | 28605 | 1 |

B at `008a123d48` remains refused for both requests. Neither first refusal reaches the separately recorded native boundary; those earlier native records stay attached to their original objects and commits. The checker and native program were unchanged.

The selected post-jFjsww entry/helper frames are 568/16 bytes. Seven final spills remain below fp-512, at offsets -520 through -568; the first refusal is an eight-byte write at fp-544. The selected representation has zero rematerialized cells and zero reused cells. Beginning saved representatives at their defining stores removed 29 initializers but did not reduce this selected frame. The prior generation's representation choices were 648/16, 552/16 and 568/16 bytes; frame-evidence.json records the current choices and selected frame.

The post-8wjan3 entry frame is 376 bytes, with thirteen rematerialized cells and zero reused cells. Its last B72832 state has destination fixed offset 529 and variable maximum 32000. An eight-byte write has exclusive end 32537 for a 32536-byte value. The guard's cursor-plus-count relation is still absent from this address. instruction-evidence.json preserves the final instruction context without reproducing the full checker log. The earlier native guard locations P0x215f/P0x2163/P0x216a and separately recorded native source boundary P0x2190 remain documented in the xrest8 receipt.

Six focused frame cases passed. The named-representative and array layouts each passed 6144 typed-state cases at -O2; an additional named-representative invocation used a definition that does not select a distinct branch and also passed 6144 cases. subset-checks.json records the exact flags and the array build's unroll-pragma warning.

Named-request counts: Tracee 0/2 -> 0/2. The prompt's last x86 census is 299/385; this task ran no application census and gained zero acceptances. No accepted requests were regenerated or loaded.

The unlanded candidates are `69a5479331` (restore private frame lifetime reuse) and `008a123d48` (begin representatives at defining stores). They were saved and dropped through wt.sh; no production change landed. Saved worktree: `/workspaces/kprog-raw/worktrees-saved/kprog-xpair1-20261206T221714Z/`. Raw generation, contexts, objects, checker logs and index receipts remain under `/workspaces/kprog-raw/xpair1/`. verification-identity.json records the candidate, verification source hashes, guest launcher source commit and checker identity.

Exact next step: start a fresh task worktree on current master. Preserve the low-word cursor-plus-count SSA value from P0x215f through the guard and destination construction at P0x2194, retaining the original wrap semantics and source operations. For post-jFjsww, shorten typed private-state live ranges before register allocation; the restored post-allocation passes and removal of representative initializers leave a 568-byte frame. Generate only these still-refused requests, compare with the objects in this receipt, and claim/load each different object once. Land when the named requests gain an acceptance. Genuine native refusals remain recorded as refusals.

No task worktree or background job remains. Rebuildable compiler intermediates are removed after retaining the frame and instruction evidence; raw objects, logs and records remain on persistent storage.
