# xframe190: native copy index interval

Request `post-0s9h2j`, Tetragon `generic_retkprobe_filter_arg`, is the only generated request in this step. Named retained acceptance counts remain Tetragon 0/33 and Tracee 0/19.

B generated at `57f9e77e53` was refused at B31014 after 65,763 processed instructions; the combined frame was 480+0 bytes. It differs from B at `548e2a8fd9`, whose recorded refusal was B101647 after 70,240 processed instructions (return dispatch P0x45f/P0x507). The inherited pipeline completed one load and indexed its refusal; this session read that verdict without a claim or reload.

B31014 maps to the eight-byte load at native P0x13f9. P0x13cb masks the count to 4095. At B31008 the iterator index has range 0..0x7fffffff; shifting it by three leaves 0..0xfffffff8 at B31010, which is added to heap_ro_zero at B31013. The first refusal is the following load. The native numeric iteration has position<count/8, hence its aligned offset fits the count bit envelope. The change rematerializes that proven envelope immediately before the original native body; the loop body, latch, exit and flags are preserved. Sparse count masks use a full bit envelope. The native rendering fixture confirms AND 4088 for P0x13eb.

Production candidates: `72acbbc891` carries unlanded f3082c3f45/57f9e77e53 stack and return-coordinate changes onto master `788969ac75`; `8a09452554` preserves the copy iterator interval. Both remain in task worktree `/var/tmp/kprog-worktrees/kprog-xframe190`. The inherited worktree xframe189 was saved and dropped. Design sentence: 逐指令 handler 内部的内存访问走普通 BPF 指针类型。verifier 用它现有的规则检查它们。

Validation: seven copy-count tests, word-copy, return-coordinate, private-store, LEA and address-semantics tests pass. No timing run was started.

Pipeline PID 1512620; generation PID 1512621, one process on CPUs 8-19 under 6 GiB. Expected completion near 2026-12-07 12:34 UTC. Outputs: `/workspaces/kprog-raw/xframe190/{generation.log,generation.exit,load.json,candidate-layout.json,bsame.log,verdicts/}`. The driver compares with retained B from xframe189 using the printed bsame result, records chains above 512 bytes unloaded, stops on retained/busy claims, and loads changed eligible B once outside the generation memory limit. Its load.json records the verification-source commit and file digest.

Next step: after the pipeline exits, read generation.exit and load.json once, then summarize the new checker log with vlog.py. On acceptance land xframe190; on refusal record its first instruction, native mapping and processed count and change that measured value. If the pipeline stops before obtaining a verdict, complete only the missing step under its existing claim. Worktree deadline: 2026-12-07 15:11 UTC. No further loads occurred in this session.
