# Five Tracee entry-context programs and bounded copy state

The five named requests have 0 accepted / 5 refused before this task and 5 accepted / 0 refused at candidate 51e11ad5acc04c419f38dc52ae55046b121356b1. These are candidate-source verdicts. Production landing is pending; this task contributes zero landed acceptances to the census.

Candidates: 0d247574c4 preserves entry-context aliases and native-width reads and carries dead-flag copy induction in C; 5567ec6a9a hoists invariant map-value dispatch; 51e11ad5ac uses the existing standard numeric iterator for the same bounded native byte positions. The combined production diff is 80 inserted / 9 removed lines across three files. No production test/configuration files changed.

At 0d247574c4, each B is refused at B209546, the u8 load for P 0x2d87; processed 16777217, stack 480 B. At 5567ec6a9a, each B is refused at B209384, source-associated with P 0x2da6 test eax,eax; processed 16777217, stack 472 B. At 51e11ad5ac, each B is accepted; processed 2353985, stack 480 B. programs.tsv and each round's evidence retain all fifteen verdicts, source commits, checker-tool identities and logs.

All five preserve P 0x2d0b's u32 read of [80,84) and P 0x3008's u64 read of [80,88). The round3 context-read evidence gives their exact B indexes. The native object SHA-256 matches the retained predecessor for every generated request. Each generated B was compared using bsame.py, reserved through the shared index before its first load, and added afterward. Fifteen read-only lookups recover the recorded verdicts. There were fifteen first loads and zero repeated loads.

The three copy forms each pass 4097 byte-position differential cases. Entry-context propagation checks cover partial writes, joins, unknown stores and helper-write overlap. Check logs are included. No timing run occurred. The standard static checker, kernel and native program were unchanged.

Landing through wt.sh failed against master 088a5fa7fd, at x86_abi.py in the first candidate commit. Master includes 6be405e9d8, which adds cell_tags tracking for exact stack zero bytes. The landing script automatically aborted its rebase. The candidate commits and patches are saved at /workspaces/kprog-raw/worktrees-saved/kprog-xctxtr4-20261204T074834Z/. The task worktree was saved and removed.

Exact next step: create a fresh task worktree at current master, integrate the three saved patches with 6be405e9d8's cell_tags/zero-byte analysis in kprog/x86/micro-prog/x86_abi.py, retaining entry-context stack-cell aliases. Start from that file, kprog/x86/micro-prog/generate_micro_sim_proofs.py and kprog/verifier_shaping.py. Check the numeric-iterator emission's non-BPF compilation guard while integrating. Generate these same five requests, compare each against /workspaces/kprog-raw/xctxtr4/round3/gen/, reuse the retained acceptance when B is the same, and claim/load/add only a changed B. Land the combined source once the named set gains with no accepted request lost.

Raw evidence is retained in /workspaces/kprog-raw/xctxtr4/ and its round2/ and round3/ directories. Generation and all loads have finished. No active generation/load processes, pending claims or expected finish times remain. The blocker is integration with the concurrent x86_abi.py change; no infrastructure blocker was observed.
