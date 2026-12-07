# Tracee affine length interval, xpair14 continued by xpair15

Candidate `4dc9aadfd5` preserves the taken native unsigned affine branch as its equivalent EBP interval, 1..110, before the helper-length transfer at P0x21bb/P0x21c0. The saved candidate includes the earlier word-copy and frame-lifetime changes. The design basis is the faithful ISA interpreter described in `kprog/docs/design.md`.

Focused arithmetic checking passed 19,275,492 comparisons and six negative recognition cases. Generation of `post-8wjan3` took 88.4 seconds. `bsame.py` reported different executable bytecode from the retained candidate at `5c44e93251`. The index claim was reserved, the changed B was loaded once, and the refused verdict was added to the index. Verification source identity and component hashes are in `verification-identity.json`.

| B source commit | Request | Verdict | First refusal | Processed | Frame |
| --- | --- | --- | --- | --- | --- |
| 5c44e93251 | post-8wjan3 | refused | B38010, P0x21c0 | 15,410 | 384 B |
| 4dc9aadfd5 | post-8wjan3 | refused | B112438, P0x2204 | 29,290 | 384 B |

The current refusal is the native byte read at P0x2204. The recorded map value has 200 bytes; a pointer at offset 152 plus copy offset 48 reaches offset 200, where a one-byte read exceeds the map value. `instruction-evidence.json` records the checker excerpt and instruction mapping. The next step is to establish the native pointer and length relation along that path.

| Application scope | Before accepted/total | After accepted/total |
| --- | --- | --- |
| Tracee named cohort | 0/2 | 0/2 |
| Tracee request generated here | 0/1 | 0/1 |
| Recorded x86 census | 299/385 | 299/385 |

The census row retains the task's supplied census; this task ran no census. The candidate was saved and its worktree removed. No production change landed. `evidence.tar.gz` retains the load log, verdict, generation and comparison records, focused check script, native instruction excerpts, and cleanup record. Retained objects remain at the paths and hashes in `retained-artifacts.json`. There are no running jobs or pending claims. `result.md` names the exact continuation.
