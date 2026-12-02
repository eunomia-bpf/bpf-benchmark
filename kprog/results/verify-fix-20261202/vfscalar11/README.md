# Map-result pointer sign comparison, 2026-12-02

The preceding vfscalar10 sign job (PID 132533) finished its two affected loads and removed its candidate before releasing the generator lock. Tetragon generic_retkprobe_filter_arg (post-0s9h2j) stopped at B5, a stack write at offset -528. generic_kprobe_actions (post-9QcPeN) stopped at B4559, a read through the nullable heap_ro_zero map value. predecessor-verdict-excerpts.txt retains both endings. Raw objects and full compressed logs remain in /workspaces/kprog-raw/verify-fix-scalar10-sign-20261202.

diagnose.py ran the normal per-request generator for generic_kprobe_actions and retained its compiler intermediates under /var/tmp/kprog-tmp/vfscalar11. Its generated object, command log and generation record are under /workspaces/kprog-raw/verify-fix-scalar11-20261202. The diagnostic source commit is 0a3b609dfd6f50eb13d116a839fb572bb26728e2 as recorded in source-commit.txt; the full recorded value is authoritative. This generation was used to inspect LLVM and produced no stock-verifier verdict.

pointer-sign-ir.txt shows the unchanged map lookup result %54229 compared with icmp sgt ptr against inttoptr (i64 -1 to ptr). LLVM folded the integer spelling into a pointer comparison. The preceding candidate only considered integer comparison operands, so it left this predicate unchanged.

sign-edit.py expresses both LLVM spellings of the unchanged map-result sign test as their equivalent null predicate for Linux kernel map addresses. It leaves derived pointers, other helpers, unsigned tests and other boundaries unchanged. trial.sh applies this candidate together with the retained PUSH/POP representation candidate inside its exclusive window. It checks both affected requests, then the Tetragon application, then all 388 requests. The same newly generated B is loaded once per request across those stages.

The existing receipt retains OTel 6/14, Tracee 17/167, Tetragon 17/117, BCC 20/25, Cilium 33/64 and Katran 0/1: 93/388. The trial also reads the preceding vfsmall8 corpus receipt if that writer commits before this window opens. New whole-application and corpus counts are pending the trial.
