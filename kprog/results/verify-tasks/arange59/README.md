# Arm64 copy tail candidate verdicts

Candidate 119f42d9180bab6de26a4f21ab34c083d7f98ad8 generated both still-refused representatives successfully. Each executable differed from its most recent retained B according to bsame.py, had a 480-byte rounded combined frame, had no retained verdict, and received one claimed stock-checker load. The loads used kprog/verify commit c65d03ba6587a59916d4e33853e8757c12664b10 and the retained arm64 checker binary. Input and result archive identities were checked before each verdict was added to the shared index. Production changes landed: 0.

| Request | Application | Verdict at 119f42d918 | First refusal | Processed instructions |
| --- | --- | --- | --- | --- |
| post-3JT6pR | Tetragon | refused | B12552, byte store | 4561551 |
| post-7d0EC6 | Tetragon | refused | B12552, byte store | 4561551 |

Named cohort accepted/refused before and after: Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6. The other nineteen requests were neither generated nor loaded. Previous verdicts remain with their original B and source commit.

At B12545 the subtracted scalar has upper bound 0xfffffffe. B12546 subtracts it; B12547-B12548 truncate and zero-extend the result to 32 bits. B12549 adds a scalar in [0, 0xffffffff] to buffer_heap_map (4352-byte value), and B12552 writes one byte. The stock checker declines this unbounded access. This candidate therefore has no named gain and was not landed.

DWARF associates the refusing store with generated C line 8429 (line entry at byte address 100392). The generated C had already been deleted by gen.py, so this receipt makes no direct generated-line-to-native-label claim. The earlier tail evidence identifies the native byte-store sequence at P 0xc08/0xc0c; its disassembly remains in /workspaces/kprog-raw/arange58/native-disassembly.txt. The measured blocker is the loss of the scalar interval at B12545-B12549.

verdicts.json retains B hashes, contexts, indexed verdicts and log paths. refusal-context.txt contains the measured instruction states. tail-lowering-excerpt.txt preserves candidate source lines 4606-4655. All raw logs and objects remain under /workspaces/kprog-raw/arange58/; supplementary evidence is in /workspaces/kprog-raw/arange59/.

The arange58 worktree was saved and dropped at /workspaces/kprog-raw/worktrees-saved/kprog-arange58-20261205T162641Z. Its existing candidate commits e130a22670 and 119f42d918 remain unlanded. Both load workers completed; the transfer server was stopped. No generation or guest load remains running.
