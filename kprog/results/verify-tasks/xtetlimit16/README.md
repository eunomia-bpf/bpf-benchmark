# OR32 lowering result and state capture

Application: x86 Tetragon. The fourteen requests in programs.tsv share the post-13aOPX B. Retained accepted counts before: 0/14; after: 0/14. No census ran.

B at candidate 52fbac7de237a2e4b5797c191259e4c69eef4600 differs from the retained general-flag B according to bsame.py. Its first load is indexed refused at B60617 after 16,777,217 processed instructions, with 496 stack bytes. Verification source is c65d03ba6587a59916d4e33853e8757c12664b10. The existing claim, add record, full load log and generated object remain under /workspaces/kprog-raw/xtetlimit15/. No acceptance load was repeated in this session.

The terminating B60617 maps to P 0x21c3, mov QWORD PTR [rsp+0x40],0x0. source-mapping.json records the generated operation and instruction-evidence.txt retains the local checker context. A processing-limit termination identifies the instruction where the budget ended; the state histogram identifies repeated instruction visits separately.

One permitted diagnostic capture for this B started in /workspaces/kprog-raw/xtetlimit16/diagnostic/. Its runner and state_log.c derive from the xlsframe13 capture path through xtetlimit14. The runner analyzes the completed capture and compresses the full state log. Diagnostic output does not create another acceptance verdict.

The candidate gained no named acceptance. wt.sh drop xtetlimit15 saved its commits and removed its worktree; drop.log records the disposition. No production commit landed. No timing ran. result.md contains the continuation.
