# arm64 Tracee path-copy branch accumulation

The two named requests retain their stock-checker refusals. Named Tracee cohort before/after: accepted 0/2, refused 2/2. The inherited thirteen-request Tracee cohort remains accepted 8/13, refused 5/13. This session generated zero objects and performed zero loads.

Baseline source 744c416db4 records post-djjiwy at B5728 after 3,916,906 processed instructions and post-zxoS6w at B4599 after 3,964,714, both at the 65,537-jump limit. Their fill-tail candidate 9312944414 retains the same refusal class. The latest fill-helper candidate 4a71a08a26 retains post-djjiwy at B4179 after 2,608,553 processed instructions (stack 384+0) and post-zxoS6w at B3361 after 2,585,992 (stack 368+0). These are retained results.

instruction-evidence.json preserves the latest B/log paths and source/verification commits, the final twenty checker instructions, frequently visited conditional instruction counts, the native instructions and the current source-layout facts. B4179 is the inner copy backedge at native 0xbbc for post-djjiwy. B3361 maps to the numeric outer-loop opening at native 0xb00 for post-zxoS6w. The existing outer counted-region representation leaves the nested variable-length byte-copy backedge in native form.

Both native inner loops first mask w2 with 4095 and bypass the copy when w2 is zero. They then compute w13 = w2 - 1, start x14 at zero, compare x13 with x14 before each read, copy one byte, advance x14 and exit on a zero byte. The path's exact bound is therefore 0..4094. The current layout analysis at native 0xba0 / 0xbc0 records maxima[2]=4095 and maxima[13]=4294967295: the nonzero branch fact does not survive through unsigned subtraction as an upper bound.

No production change landed. The unchanged ajump1 worktree was removed. The stock checker, source program, loaders and retained acceptances are unchanged.
