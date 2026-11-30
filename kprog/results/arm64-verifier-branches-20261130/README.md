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

Both captured mappings completed, with verifier/ELF opcode matches:

| Request | Original P | Processed | BPF PC | Captured generated C | Native instruction |
|---|---|---:|---:|---:|---|
| 4 | execve_send | 198,596 | 3,561 | line 1,187 | `0x558: tbz x2, #63, 0x570` |
| 13 | generic_kprobe_process_filter | 133,973 | 5,091 | line 1,662 | `0x760: ldr x8, [x2, #8]` |

The retained traces contain 163,455 instruction lines over 438 distinct PCs
and 122,555 lines over 361 distinct PCs, respectively. These are counts in
the bounded retained logs, not total executed instruction counts. The failing
load's emitted branch reads `kprog_unspec`; the bit-test lowering compares the
modeled scalar's sign. These locations identify where the limit was reached,
not a proof that either instruction independently causes the state growth.
No verifier acceptance or production fix is claimed.

`current-generation` replays these exact captured P bytes and kernel-derived
map shapes through the current ARM worker and the single ARM BTF. It leaves
P and compiler flags unchanged and generates B only, without the old native
simulator compilation stage. Both cases are attempted and failures retained;
any failed generation returns nonzero. Its output is not a stock-verifier
verdict. This separates historical B behavior from today's generator before
changing any common semantics.

Replay 2942255 generated B for both requests using the current common worker.
The original P bytes and captured map shapes were supplied unchanged, with
the canonical ARM target BTF. The commands/artifacts remain in the persistent
`current-generation/{4,13}` directories; this is not verification or execution.
`compare-generation` compares executable sections, input identity, and generated
C against the archived requests. Executable equality alone does not establish
equality of BTF/relocations or a new verdict under a running kernel.

First comparison: both P inputs, captured metadata and generated C are
byte-equal. B's `.text` subprogram is unchanged; its main sections differ
(request 13: 18,586 to 18,925 instructions; request 4: 10,749 to 10,871).
These B instruction counts describe verifier inputs, not native code-size work.
Compiler provenance exposes a fixture difference: host Python selected
`/usr/include/x86_64-linux-gnu`, while the captured broker used the canonical
ARM sysroot. Thus the executable delta cannot be attributed solely to generator
source changes. Preserve the comparison and first outputs, set the existing
`KPROG_ARM64_SYSROOT` to that same ARM root in the replay fixture, and repeat
the two inputs in a fresh output directory. Production worker flags and P stay
unchanged. `compare-generation` now also retains both recorded command streams.

Matching-sysroot replay 2978012 completed generation and comparison for both
requests. P, map metadata and generated C remain identical to the historical
capture. Executable B is byte-equal to the first host-header replay and still
differs from the historical B. Thus changing the sysroot does not explain the
executable delta in these cases. The retained command streams still differ in
broker versus direct compilation; compiler identity and full verifier inputs
remain to isolate. This is generation evidence, without a new stock verdict.
