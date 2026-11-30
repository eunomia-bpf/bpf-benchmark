# Verified-path kernel limits, 2026-11-30

Following coordinator 2026-11-30T00:41Z item 1 (plus the 00:42Z selftest addition).
Performance remains frozen at its recorded version; this work reads verification
evidence and changes only the two explicitly authorized kernel configuration values.

`make -f kprog/results/verified-limits-20261130/Makefile measure` reads retained
service archives under `/workspaces/kprog-raw/{verified,perf,omp}`, plus published
ARM guest archives whose raw service archive was retired during root replacement.
Every request carrying `simulator-failure.json` contributes its rejection and B
objects. Source archive/member and original entry symbol identify each row.

The processed count in a complexity rejection is censored by the current limit;
it is not the program's eventual successful verification cost. For stack needs,
the reader records both the first rejected R10 offset and the deepest emitted
R10 access or explicit copied-frame-pointer-plus-immediate address in the complete
B object. The latter is per frame, not a call-chain analysis. Historical captures
and duplicate requests remain separate evidence. Neither a limit change nor this
offline census establishes acceptance; the rebuilt-kernel runs must establish it.
