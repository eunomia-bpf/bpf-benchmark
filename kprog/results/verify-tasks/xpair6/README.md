# xpair6: retained sum reconstruction and native interval evidence

This continuation recovered the completed xpair5 receipt and restored its four saved candidates on master `5bf4d9cbde` through the task worktree. The restored production files match all four hashes recorded for candidate `59bd066eb2`. The restored commits are `2ffaa8824b`, `ee9b45466d`, `1028f444ca`, and `b927143962`; none was landed.

The predecessor generated post-8wjan3 once and compared it against the retained xpair3 B: executable bytecode differs. Its claim returned 1 (reserved), its single load produced a refusal, and the verdict was added to the shared index. This continuation's read-only lookup retained that refusal from xpair5. The predecessor's generator, load-tool identities, source hashes, focused checks and indexed verdict are preserved in the adjacent xpair5 receipt. This continuation generated and loaded zero programs.

| Application | Named requests | Before | After |
| --- | --- | --- | --- |
| Tracee | post-jFjsww, post-8wjan3 | 0/2 accepted | 0/2 accepted |

The recorded x86 census remains 299/385; no census ran. post-jFjsww keeps its earlier refusal without regeneration or reload. B for post-8wjan3 at `2c12265395` remains refused at B51331, processed 28101, frame 400 bytes. B at `59bd066eb2` remains refused at B44022, processed 4517, frame 392 bytes. The latter first refusal maps to destination P0x16a4; it does not reach the independently recorded native source read P0x2190. No verdict changed.

The instruction evidence shows both original cursor caps (`cmp ecx, 31999; ja ...`) and both original u32 sum caps (`cmp r15d, 32000; ja ...`). The matched cursor is therefore at most 32000 on the native fallthrough. The modular reconstruction is a concrete bit identity, but the retained checker state represents the reconstructed destination cursor with variable maximum 0xffffffff. The source-derived cursor interval has been lost.

A new read-only query of `x86_scalar_facts` returns cursor interval [1, 65536] and no count interval at each native sum P0x166f and P0x215f. That query does not establish a non-wrapping sum. It therefore supplies no justification for replacing the original u32 relation with wider subtraction. The original native count definitions, cursor definitions, guard branches and destination instructions are retained in `xpair6-native-interval-evidence.json`. `xpair6-analyze.py` reproduces these queries against a named repository root and the retained native object.

The measured-cause completion alternative is met. No acceptance gain justified landing. The restored worktree was saved and dropped at `/workspaces/kprog-raw/worktrees-saved/kprog-xpair6-20261206T231441Z/`. No background job or pending claim remains. Raw evidence stays under `/workspaces/kprog-raw/xpair5/`.

Exact next step: trace the native count definitions across every reaching predecessor of P0x166f and P0x215f, retaining the original cursor SSA and its cap. Establish a count interval before using a non-wrapping end-relative relation; paths lacking that proof keep the original modular relation. Then generate only post-8wjan3, compare with xpair5's retained B, and claim/load a changed B once. Genuine native source-boundary refusals remain declined.
