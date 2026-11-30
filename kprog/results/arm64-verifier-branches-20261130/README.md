# ARM verifier branch-state refusals

Following the 2026-11-30T00:41Z verification-only order, item 4. Diagnose the
retained Tetragon `execve_send` and `generic_kprobe_process_filter` refusals
independently of the currently blocked kernel stack-limit build.

The stock kernel message `The sequence of 8193 jumps is too complex.` comes
from `push_stack()` in `kernel/bpf/verifier.c:2144-2147`. It increments the
pending verifier-state linked-list size and checks a separate limit of 8,192.
`pop_stack()` decrements that size. This is neither the processed-instruction
budget nor a count of straight-line source jumps. No limit or assertion changes
are made by this investigation.

`make -f kprog/results/arm64-verifier-branches-20261130/Makefile diagnose`
reads the two actual request capsules, checks the final reported BPF opcode at
its selected-entry PC, and uses captured DWARF line information to locate the
generated C statement. ELF objects remain in memory; source is inspected without
recompilation. Full disassembly and reports stay under the persistent raw output
directory. Trace counts describe retained log lines, not complete execution or
program coverage. Any source mapping remains limited to available debug data.
