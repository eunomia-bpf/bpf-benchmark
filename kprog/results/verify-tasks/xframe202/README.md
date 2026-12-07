# xframe202: native copy-tail TEST snapshot

The completed xframe201 capture of B at 563cb3f094 places its heaviest true cyclic head at B31573/P0x1422. The differing R5 state includes changing upper bits. The candidate snapshots the low three bits of the native lane before the proven copy loop and its complete tail diamond, then computes the five native TEST flag results from that snapshot. It leaves the full native register value and memory operations intact.

Design sentence: 用 eBPF C 写一个目标 ISA 的忠实解释器。 The change belongs to faithful specialization before the standard checker.

Eighteen focused tests pass. The full native diamond test checks both saved copy values remain declared and the snapshot is absent when its unchanged lane cannot be proved. The candidate is committed in its task worktree; generation and its conditional first load are running. Landed-source counts remain Tetragon 0/33 and Tracee 0/19. result.md names the exact continuation, PIDs, output paths and worktree deadline.

instruction-evidence.json lists the three heaviest true cyclic heads, their source contexts, differing registers and stack slots, and the earlier xframe199 heads. B31764 has no direct source line, and B75122 is an inlined byte-load return with no unique native P attribution. Those missing source fields stay recorded.
