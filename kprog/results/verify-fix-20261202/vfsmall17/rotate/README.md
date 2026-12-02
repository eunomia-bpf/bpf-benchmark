# Loop control flow and rotate lowering, 2026-12-02

B computes rotations using complementary counts modulo the operand width.
A zero count therefore combines two zero shifts and preserves the operand,
without a special-case branch. The existing independent bit-walk oracle checks
both rotation directions and all widths, compiled with undefined-behavior checks.

The MIR compiler exchanges conditional branch destinations and inverts the
comparison when its taken edge exits a strongly connected component and its
other edge remains inside. The original predicates and successors are preserved.

Native P and the stock checker retain their recorded hashes. The affected
execve_map_update program, every Tetragon program and all 388 programs are
checked on newly generated B. Counts are 95 to 96, retaining all earlier
acceptances. Application and program counts are recorded in counts.tsv and
programs.tsv. verification-tool.txt records the tool commit. source.txt and
objects.tsv record source and object hashes. Each new B is loaded once.
Raw products remain under /workspaces/kprog-raw/verify-fix-small-20261202/vfsmall17/rotate.
