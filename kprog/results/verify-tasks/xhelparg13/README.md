# Copy-loop continuation and verifier options size
Production commit: 508fd438b146880fc4b7de0b44b8087745cb7257 Bound the verifier log options copy to its compiled size

The verifier log wrapper copies the caller's load options and sets the copied size to its compiled structure size. The previous binary copied 112 bytes while preserving a caller size of 120 bytes. The unit input reproduces the size mismatch before the change (exit 134) and passes after the change with both system and prefix headers. Function metadata and log options are checked without a kernel load. The first loads of new B with the corrected binary reach instruction analysis. Its build inputs and recipe are in evidence/.

Tracee original cohort: 12/13 -> 12/13. Including the context pair: 12/15 -> 12/15. Full assigned Tracee cohort with the three range requests, post-ByqAD8 and accepted post-q9evfW: 13/20 -> 13/20. Tetragon named pair: 0/2 -> 0/2. These are task cohort counts; the all-program census was not run.

Round3 uses a global scalar-source copy subprogram. Round4 uses a static pointer-source copy subprogram. Round5 uses the stock untrusted probe-source pointer annotation in a global subprogram. Round6 also expresses native count <= bound and nonzero last byte implies count == bound. Each core candidate has changed B and identical P. The three requests remain refused in each round. Round6 ends at B153453 (post-LfbSoQ), B155517 (post-3EJcuD) and B184958 (post-dn41Tr), with 16777217 processed instructions each. The final loop candidate remains saved in evidence/final-loop-candidate.patch and was removed from the worktree before landing the independently checked options-size fix.

Round6 generated the other nineteen B objects and compared each against its retained B and P; every P is identical. Those nineteen candidate objects were not loaded. Their existing verdicts remain the master counts above. The nine refused requests have no established P-side cause. The exact native eight-byte copy loop at P0x4752 and its 4/2/1-byte tail in post-fg2gAp/post-vGBOlO has zero matches in the existing byte-copy recognizer.

Three diagnostic repeat loads of the round2 objects were issued while attempting to capture metadata with a preload library. The loader is statically linked, so that capture did not intercept the calls. These runs are retained in runs/diagnostic-duplicates and contribute no new acceptance. The subsequent capture-only binary returns before a kernel load; its records are in runs/capture-no-load.

The corrected verification binary is /workspaces/kprog-raw/xhelparg12/metadata/verify-b. The default /workspaces/kprog-raw/verify-separate-20261201/bin/verify-b still has its December 2 build. Loads in rounds3 through6 use verification-code commit 3ea9b98942b64f9c72f1ef0f64e8151f0b08a840, rebased and landed as the production commit above. The kernel, P, workload and performance data were unchanged.

The status call begun near 20:29 UTC returned at 22:27 UTC following transport timeouts. All generation and loads had completed before closeout. The xhelparg12 worktree was landed and removed.
