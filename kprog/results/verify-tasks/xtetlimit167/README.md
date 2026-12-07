# Compared scalar carry verdicts

Candidate `36cb6fe769c0bafc25582c4c8384dac4a2e6d1cb` was generated and checked by xtetlimit166. Generation and both result stages completed successfully. Tetragon remains 0/14 accepted; the named representatives remain 0/2. Other applications are outside this task.

| Request | Comparison with xtetlimit164 B | Verdict at candidate | Action |
| --- | --- | --- | --- |
| post-13aOPX | different | refused | one first load, reserved then indexed |
| post-1O5BCt | different | refused | retained matching verdict; zero loads |

The first refusal is B22474, the read at P0x2244, after 33,297 processed instructions. The checker reports 440 stack bytes; both objects have 448-byte frames. These match the earlier B22474 / 33,297 refusal recorded in xtetlimit166's before-instruction evidence. The generated executable section has 46,338 instruction slots per representative. The second representative shares the first's B digest and request context in the verdict index.

P0x2235/P0x223c establish an unsigned low-word interval of 0..1000 on fallthrough. P0x223e copies it; P0x2241 clears its low two bits. The candidate rendering keeps the flag update and carries the compared scalar into the adjacent copy. In emitted B, B22397 narrows R2 to 0..1000, while B22400 reloads the word from private register storage. That value reaches 0xfffffffc at B22404 and feeds the refused read at B22474. Candidate BTF line information maps B22397/B22400 to the cached comparison, B22401 to the adjacent copy, and B22473 to the native data load. Instruction and source excerpts are retained in instruction-evidence.json.

The prior focused checks passed: comparison 3, external word 3, typed restore 2, field forwarding 13 (21 total). This task read completed outputs and summarized the existing checker log with vlog.py. It performed zero generation, claim, load or test reruns.

Launcher source: `36cb6fe769c0bafc25582c4c8384dac4a2e6d1cb`. Guest verification source: `42fcceacadeccb063f960d8a1beeaca6b036c403`. Hashes, original index records, generation provenance, comparisons, checker log and test summaries are in evidence.tar.gz. Original raw outputs remain in /workspaces/kprog-raw/xtetlimit166/.

The candidate remains unlanded. wt.sh saved and removed its task worktree at 2026-12-07T08:16:04Z; the patch is in /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit166-20261207T081604Z/. Completed compiler scratch was removed after extracting instruction evidence. No background jobs remain.

Exact next step: restore the saved candidate in a fresh task worktree and preserve the same compared scalar interval through the emitted P0x223e copy and alignment into P0x2244, retaining native flag semantics and a frame at most 512 bytes. Generate only the still-refused representatives, compare with these retained objects, and load each changed newly reserved B once. The remaining twelve requests follow only after a representative gains. No external blocker.
