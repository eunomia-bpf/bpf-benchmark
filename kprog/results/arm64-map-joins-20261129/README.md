# ARM map identity at agreeing control-flow joins

Continue todo section0's2026-11-28T15:52Z block and the ARM slowdown diagnosis. The measurement images stay fixed during the coordinator's rotate/Spark11.

The retained, byte-identical Tracee `trace_sys_exit` P has a concrete identity-preservation opportunity. Its PID-filter outer lookup at `+0x39c` returns the inner map, saved in `x25` at `+0x3a4`. Paths through `+0x3dc`, `+0x3f4` and `+0x404` do not write `x25` and meet at `+0x410`. The second inner lookup at `+0x424` reloads `x0` from `x25`. The ARM linker currently clears every register fact at each direct branch target, so it cannot select the known inner-map shape there. The raw disassembly is retained under `../arm64-run8-9-regressions-20261129/tracee-exit-code/tracee-objects-run9-trace_sys_exit.stdout`.

The new actual-ELF unit regression tests agreeing paths and one-path overwrites of `x25` through either a64-bit or a32-bit move. It requires typed selection only for agreement; unknown identities must keep normal dynamic dispatch. This detects unnecessary helper dispatch without changing lookup semantics, adding selectors, or executing a kernel program. The source precedent is x86's common meet rule in f4c989f4c.

`check.py before`/`after` uses the existing native-link unit-test Make target on CPUs16/18 with imageSH and its established48GiB cap. It compares the canonical production linker bytes before/after. Existing production images, kernel, compiler flags and benchmark settings remain unchanged. This static opportunity is not a quantified explanation of the run9→10 timing increase; installed proofs, bindings and path frequency remain separate evidence.

The before job2220338 completed11:10:18.257142Z:18 tests passed and the new agreeing-join ELF regression failed at the missing typed lookup assertion (leftfalse/righttrue). The existing Make target returns2 after cargo's test failure; this is the intended semantic regression, not a compilation error. The canonical2,802,976B production linker is byte-equal. `before.json/stdout/stderr` and the launch log retain the complete result. No guest/image/runtime code changed.
