# Auxiliary frame continuation

| Named application cohort | Before accepted | Recorded accepted |
| --- | --- | --- |
| Tetragon | 0/33 | 0/33 |
| Tracee | 5/25 | 5/25 |

At aaf767e1fc, post-TNNfTY was first loaded in batch-043: refused at B43285, processed 16,777,217 instructions, stack 512 B. At 3dc7603ddd, batch-046 produced a different B and its first load refused at B45769, processed 16,777,217 instructions, stack 504 B. Both verdicts were durably indexed. The native proof objects are byte-identical; native-proof.json records their hashes.

The four-line change at 3dc7603ddd represents 64-bit saves whose scalar value is bounded by 0xffffffff with architectural bytes. The focused checks preserve external-pointer representatives and the 0x100000000 boundary. At that commit, three controls retained indexed acceptance with equivalent B. Changed post-NseALb and post-nTe0IC were each loaded once in batch-047 and accepted: 505,992 / 614,030 processed instructions, both stack 440 B. The preceding accepted B retain their verdicts.

8bc8656986 applies the retained arange12 candidate to the two named Tetragon requests, post-7Jk1zZ and post-JJoagQ. Their preceding B at /workspaces/kprog-raw/arange11/gen-wide refused at stack stores -608 (B140019) and -616 (B141906). At 8bc8656986, post-7Jk1zZ produced a different B and its one batch-048 load refused at B142910, a four-byte stack store at -600; 30,263 instructions were processed. That verdict was indexed. post-JJoagQ initially recorded a generation error because its entry was supplied as generic_kprobe_filter_arg; its retained gen.json supplies generic_retkprobe_filter_arg, and generation with that corrected request remains active in gen-range42b/. Final-source controls are also active. result.md names their processes and continuation.

No production change has landed. candidate-commits.tsv lists all fifteen candidate commits in the retained worktree, including the thirteen predecessor commits. The current pair contributes 153 additions and 5 deletions. The verifier tool source is 508fd438b146880fc4b7de0b44b8087745cb7257; loads use retained-verify-b29 with SHA-256 9e2a2f824b3663bab7ceb995fb6ee0817862ff8cc9a4e8172a2d8ecb537d044e. Raw objects, contexts, comparisons and logs remain under /workspaces/kprog-raw/aframe37/.
