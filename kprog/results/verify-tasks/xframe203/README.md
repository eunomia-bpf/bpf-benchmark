# xframe203: exact native copy-tail TEST values

For post-0s9h2j, B generated at f64d6b83d8 was refused once at B38886/P0x1584 after16777217 processed instructions, with frames480+0. The prior563cb3f094 B was refused at B39098/P0x1585 after16777217 processed instructions. Each verdict stays with its generating source and B. The xframe202 B differs from the xframe200 B according to bsame.py and its first load was indexed successfully.

Candidate a767b52071 keeps each proven TEST value explicitly masked at its flag use. The native lane, memory operations and flags are preserved. Eighteen focused tests pass. Generation and first-verdict processing are running under PID1854760, with generation PID1854763. The complete continuation and cleanup instructions are in result.md.

Landed named counts: Tetragon0/33 before and0/33 after; Tracee0/19 before and0/19 after. No unlanded gain is counted.

The xframe202 worktree was saved and removed. Candidate source is committed in the single xframe203 task worktree. Raw logs and evidence remain under /workspaces/kprog-raw/xframe202/ and /workspaces/kprog-raw/xframe203/.
