# Next step

The copy/fill caller-stack correction is landed as 63ebdd669223b237bc1cd71c9bf488b85c7452bb. This session completed one candidate and the full 13-request generation/load batch. Start from README.md, programs.tsv, refusal-windows.txt and P-mappings.json in this directory. Raw products: /workspaces/kprog-raw/xhelparg4/gen/; full current logs: verdicts/ here and /workspaces/kprog-raw/xhelparg4/verdicts/.

Create the next task worktree from current master and diagnose post-7t9BDI first. P+0x11dd reloads RAX from [rsp+16], P+0x11e2 forms RDI=RAX+60, and P+0x11fb calls bpf_get_current_comm. B36021 reloads that address from simulated-stack-map offset 16 as scalar; B36023 finds its type tag zero; B36210 refuses R1. Trace the original store to [rsp+16] and the first operation that clears or changes its fact. Compare the same chain in post-GGEWu5 ([rsp]), post-GJJQGA ([rsp+8]) and post-O6Ccyo ([rsp+8]); choose the matching shared shaping pass if the loss is B-side. Preserve the native program and stock checker.

Separately diagnose post-LfbSoQ: P+0x2bbf forms RDI=RAX+RCX, +0x2bc3 adds 142, and +0x2bd7 calls bpf_probe_read_user_str; B144975 refuses scalar R1. For post-q5UtGl start at P+0xfd0's byte store and trace RDI's origin plus the preceding P+0xfb3 branch; B35153-B35155 forms R3 from zero R9 plus scalar R2 then stores a byte. Establish the P-side or B-side cause from the original native instructions and retained proof object. The six pending classifications are not recorded as P-side causes yet.

Newly generated B is compared with this session's retained B before any future load. Identical B keeps its verdict. The seven accepted request IDs are post-BmIydG, post-IJen2h, post-UL37I6, post-d0uhYQ, post-gkyVsF, post-lMhRCh and post-tWMlC2. Coordinator census supplies application-wide counts after the landed commit.

Blockers: none active. The missing INNER argument was corrected before any B load. No live task process or worktree remains.
