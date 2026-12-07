# xtetlimit165: completed representative comparison

Candidate `702893db84a506e005010a1d9b8d855e43d52fbe` generated both representatives successfully in xtetlimit164. Both executable B comparisons are `same`, fingerprint `35ff556fea76945d8d21295404a19067447dac5d28c191afe28b0132fe0fd43a`. Each keeps the retained refusal of B generated at `ff392a419b`. This step performed zero generations, zero claims and zero loads. The predecessor pipeline exited `0 0`.

| Application/cohort | Before | After |
| --- | --- | --- |
| Tetragon | 0/14 | 0/14 |
| Named representatives | 0/2 | 0/2 |

Requests `post-13aOPX` and `post-1O5BCt` retain the refusal at B22474 / P0x2244, 33,297 processed instructions, checker stack 440 bytes, object frame 448 bytes. Earlier B at `ed0dd57962` remains refused at B22563 / P0x2244 after 12,118 processed instructions. Each current object contains 46,338 instruction slots.

The source comparison at P0x2235/P0x223c bounds the unsigned low word by 1000. Its copy at P0x223e and alignment at P0x2241 preserve an offset in 0..1000 for the read at P0x2244. B22397 narrows w2 to 0..1000, but B22400 reloads the unchanged source value from private register storage, and B22404 carries an upper bound of 0xfffffffc into B22474. `instruction-evidence.json` retains the checker excerpt and maps the candidate instructions back to source positions.

The candidate removed the explicit direct-comparison fallthrough memory clobber while retaining source flags and control flow. That source change produced identical executable B. This comparison therefore does not establish that clobber as the cause of the reload. The next change must address preservation of the compared scalar through the private-storage reload itself. The predecessor records twenty passing focused semantic checks; this step introduced no production change.

Generation and verification identities are in `verify-identity.json`. The stock-checker log is retained at `/workspaces/kprog-raw/xtetlimit163/candidate2-load-post-13aOPX/x86_kvm_corpus_20261201_164031_677736-post-13aOPX.log.gz`; `vlog.txt` records its summary. Complete pipeline output remains under `/workspaces/kprog-raw/xtetlimit164/`.

The candidate did not gain a named request and was not landed. The predecessor worktree was saved and dropped at 2026-12-07T07:44:16Z, before its TTL, under `/workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit164-20261207T074416Z`. Completed compiler intermediates in `/var/tmp/kprog-tmp/xtetlimit164` were removed after instruction mapping. Raw data remains on persistent storage. No background jobs remain for this step.

Next step: restore the saved candidate into a fresh task worktree and inspect the generated private-register accesses around P0x223c/P0x223e. Implement a source-proven scalar-value carry across that fallthrough, preserving flags and the native 0..1000 bound with a frame at most 512 bytes; generate only the two still-refused representatives, compare each B, and load only a newly reserved changed B once. The remaining twelve requests are conditional on a representative gain. No external blocker.
