# Scalar refusal classification, 2026-12-02

The committed PUSH procedure `../vfscalar7/push.sh` was started again as PID 88267 at 10:11Z. It remained in `flock -x` before the packet-bounds build or any generator edit. `lock-evidence.txt` records batch shell 84715, stopped dispatcher 84740, and newer batch shell 89701 with dispatcher 89728 retaining descriptor 9 on the generator lock. Both batch scripts acquire a shared lock for the entire generation batch; their private generation scripts do not use the per-request lock in `kprog/verify/gen.py`. The stopped dispatcher retains that descriptor after its active compilation completes.

The waiting job and its flock child 88271 were terminated, and this job's `generator.want` marker was removed. Other tasks and their markers were preserved. `generator-diff.txt` is empty. This task produced no B, stock-verifier verdict, compiler rebuild or production change. Raw job output remains in `/workspaces/kprog-raw/verify-fix-scalar8-20261202/push.log`. `source-commit.txt` records HEAD at receipt preparation.

`counts.tsv` retains the 388-request counts from vfscalar7, derived there from `verify-baseline-20261202/verdicts.tsv` plus the five acceptances in `verify-fix-scalar3-20261202/vA`: OTel 6/14, Tracee 17/167, Tetragon 17/117, BCC 20/25, Cilium 33/64, Katran 0/1; total 93/388. After counts are unmeasured.

## Native scalar-address reads

`native-accesses.txt` gives canonical native-proof disassembly and object hashes. Tracee `trace_security_bpf` (post-039emL) calls `bpf_get_current_task` at P 0x168, adds 44 to its scalar return, checks its sign, and reads four bytes at P 0x179. OTel `read_task_struct` (post-PEKabK) calls the same helper at P 0x53, adds an offset from a map, checks the resulting address's sign, and reads eight bytes at P 0x6a. The simulator's helper body calls that same scalar-returning helper (`x86_sim_local_bpf.h`, `X86_SIM_BPF_CALL_bpf_get_current_task`). These P-side scalar dereferences retain their recorded refusals.

## Kernel data-symbol reads

`kernel-symbol-sites.tsv` records 13 Cilium sites from the retained scalar-refusal mapping (`verify-fix-scalar4-20261202/retained-sites.tsv`). Each generated source has `extern const void jiffies_64 __ksym`, materializes its address, then performs the native eight-byte load. The canonical native-proof disassembly confirms the named-symbol relocation and read for `tail_ipv4_policy` (post-1nhecH, P 0x93c/0x943). These are retained sites, not new checks.

`kernel-symbol-trace.txt` records the retained stock-verifier rejection for that program: B 2021 materializes a numeric kernel address and B 2023 reads through it. The generator emits the untyped declaration in `micro-prog/generate_micro_sim_proofs.py`; `libnativeloader/src/native_loader_trusted.cpp`, `relocate_trusted_proof`, explicitly binds void-typed externs to numeric kallsyms addresses. A declaration-only change would reach its unbound-extern failure: the typed-variable relocation case is absent. This identifies the declaration-and-relocation class for further compiler work; no acceptance result for a typed form is claimed.

Next: the owners release the inherited shared descriptors, then run the committed PUSH procedure through its two affected programs and all 388 requests. The subsequent data-symbol class needs preservation of the real symbol's type and extent through generation and ordinary typed relocation, checked against kernel BTF and the stock verifier. Generic scalar-address dereferences keep their refusals. No kernel, checker, native P, benchmark framework or timing entry was changed.
