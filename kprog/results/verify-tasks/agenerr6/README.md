# Pairwise bound refinement

This candidate preserves both arm64 pairwise-loop stages and materializes the native counter before the bound test. An empty read/write register constraint preserves its exact value while keeping the bound comparison on the scalar subsequently used for addressing. Native comparisons, flags, exits, and increments remain emitted. The stock checker supplies each program's verdict.

The predecessor ab14214928033927d6d30247ce49777f8f045aa1 generated all three named Tracee requests and retained three refusals: post-BYpc61 and post-JKA8lH at B5275; post-xKDiTz at B8531. Each byte load could reach offset 64 of a 64-byte value. Named generation was 3/3 and acceptance 0/3.

Twelve focused structural checks pass, covering stage ordering, exits, and recognition boundaries. Raw generation, source diffs, and comparison records live in /workspaces/kprog-raw/agenerr6. This receipt is completed when generation and first-load results are collected.
