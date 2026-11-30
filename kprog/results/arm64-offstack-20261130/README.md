ARM verification-only off-stack storage, coordinator 2026-11-30T03:16Z.

Architectural bytes use the same private `.bss.kprog_stack` map as x86.
Typed pointer representatives remain local to the stock verifier; aligned
reloads, partial writes, release, and whole-word copies follow the existing
tag rules. Host/Clight storage keeps its existing representation.

The corrected oracle passed 20 host checks and 25 BPF-shadow host checks
under UBSan. Offline ARM generation of the bounded 1024-byte fixture passed;
its deepest explicit R10 access is 144 bytes. `passed-offline/` retains
commands, generated C/B, disassembly and output. Spark KVM supplies the
actual ARM verifier verdict and native execution. Earlier fixture build
failures remain alongside these results.
