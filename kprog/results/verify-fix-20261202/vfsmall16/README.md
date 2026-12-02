# Auxiliary stack and loop trials, 2026-12-02

The inherited inline-assembly loop-layout candidate generated four comparisons
and LLVM 18 failed with SIGSEGV in the final MIR-to-object stage. Its window
restored packet_bounds_ir.cpp and rebuilt the shared packet-bounds binary.

The MIR candidate inverts conditional tests whose taken successor exits the
strongly connected loop component and exchanges their branch destinations.
The newly generated execve_map_update B reached induction value 32767 and the
stock checker reported a sequence of 65537 jumps. Its frame depth was 16 bytes;
the load processed 1146900 instructions. The window restored whole_word_spills.py.

The retained application counts come from vfsmall13's 388-program census.
These two restored trials introduce no production change. Each directory records
the source parent, verification-tool commit, applied patch and generation result.
The layout directory retains the first stock-checker load log for its new B.
Raw scripts and products remain under
/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall16 and vfsmall15/loop2.

The unit-induction interval candidate expresses the constant equality exit as
an equivalent unsigned range comparison. The B backend emitted an equality
comparison against 32767. Its first stock load reached induction 21845 and
reported the same 65537-state limit, processed 720924 instructions and used
16 bytes of stack. The source was restored.
