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
These are component regression checks; application acceptance uses the frozen
functional-check entry. The verbose six-app run passed five apps; Tracee's
case returned 2 after its guest exited 255. Its raw evidence is collected by
the existing `core-header-route-20261128/archive_check.py` recipe.
