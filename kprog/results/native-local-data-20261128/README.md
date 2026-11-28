Tracee's verbose functional check reproduced the startup fault at guest uptime
256.078107. Native program 253 starts at `ffffffffc06a05a0`; the instruction at
offset `0xa39` stores one byte to `ffffffffc06a45b8`, offset `0x4018` inside
its read-only executable image. The kernel reports a supervisor write
permissions violation and a fatal exception. The source declaration is
`static bool alerted_find_vma_unsupported` in Tracee's `common/memory.h`.

The current x86 linker embeds a section-relative `.bss` reference in its
executable literal pool. Mutable source globals belong to the application's
data map. Load-time compilation must retain their original names and emit
interposable references so the existing loader and linker bind that storage.
The regression exercises local zero-initialized and initialized data through
two entries sharing external storage, and checks references on both ISAs.

Reproduction: `make -C kprog/results/native-local-data-20261128 before`.
The baseline reaches an additional manifestation of the same binding defect:
the selected entry's initialized local data receives a section-relative `.data`
reference, which proof extraction rejects. Both mutable globals have zero
interposable references in that object. Its complete compiler and linker
diagnostics remain under `before/`.
After rebuilding the canonical compiler, run the `after` target.
The corrected compiler passes both ISA relocation/proof checks. The actual
Tracee sched-process-fork entry keeps `alerted_find_vma_unsupported` as a named
external proof reference on both ISAs. The x86 executable regression returns
31/32 and 91/92 across two entries and two externally supplied storage states;
the shared count ends at 91 and the alert byte at 1. The first execution
harness omitted the loader's map-patch application; its zero-address fault and
subsequent correction are retained in `first-after-records.tar.gz`.

`run_check.py` uses the accepted canonical producer receipt to replace the
single x86 runtime image, verifies its payload with the existing image recipe,
then launches the frozen default six-app functional check on host CPUs 8–15.
Application outcomes and work evidence remain the next acceptance step.
The completed check supplies Tracee application evidence in `functional-result.md`
and exposes Tetragon's initializer-only helper slot. LLVM global-use analysis
now leaves initializer-only private storage to normal constant folding and
preserves shared bindings for written or escaping storage. Both architecture
checks pass on the unchanged Tracee and Tetragon source objects; the x86
shared-storage execution results stay the same. The named `local-data-usage`
validation run uses those results and preserves the previous run's records.
These are component regression checks; application acceptance uses the frozen
functional-check entry. The verbose six-app run passed five apps; Tracee's
case returned 2 after its guest exited 255. Its raw evidence is collected by
the existing `core-header-route-20261128/archive_check.py` recipe.
