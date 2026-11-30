The 2026-11-30 verification-only order requests the canonical x86 kernel's
stock `test_verifier` and `test_progs`, followed separately by selftest programs
through kprog's five-step path on both ISAs. This directory begins the first
of those tasks. It changes no kernel test source or benchmark setting.

Build entry: `make -f kprog/results/kernel-selftests-20261130/Makefile build`.
The one output directory is
`/workspaces/.agent-state/kprog-ck/kernel-selftests-x86`; persistent build logs
and source/kernel revisions go under
`/workspaces/kprog-raw/perf/kernel-selftests-20261130`.
The build uses the existing kernel source, canonical x86 vmlinux/BTF, LLVM 18
and two compile jobs. It neither boots a guest nor accesses the runtime image.
Guest execution and its results remain pending. Build success alone is not a
selftest pass or application-verification result.

`fixtures` builds the upstream test modules and userspace fixtures expected
by `test_progs`, against that same canonical kernel. `run` executes both
stock test programs serially in a four-vCPU x86 KVM guest on CPUs 16–19.
It records each program's unfiltered output, exit code and kernel log, and
continues to the second suite if the first reports failure. It does not run
the separate five-step-path evaluation or any timing workload.

First build exited 2 at `progs/bpf_iter_tasks.c:98`: the generated header
does not declare `bpf_copy_from_user_task_str`. `test_verifier` was built;
`test_progs` was not. `build-first.log` preserves the complete build output.
The canonical kernel defines `__bpf_kfunc` without declaration tags, while
its bpftool emits kfunc prototypes only for those tags. The generated
header's kfunc block is consequently empty, although the kernel's actual
function and BTF registration exist.

`headers` emits declarations from the actual canonical BTF for source-registered
kfuncs into the one generated selftest `vmlinux.h`. Disabled/module functions
absent from this vmlinux contribute no declaration. It changes no kernel,
bpftool or stock-test source, and missing declarations still fail compilation.
Its emitted count and before/after header hashes are recorded for review.
The resumed build and guest execution have not yet completed.

The retry reached a separate canonical-configuration issue: `progs/bpf_smc.c` requires `struct net.smc` and `struct smc_hs_ctrl`, both absent from this kernel BTF. `build-smc-failure/` retains its complete build output and exit code 2. The built `test_verifier` can run explicitly with `SUITES=test_verifier`; full `test_progs` remains pending. Suite selection is recorded in the Make invocation, and all selected test output and statuses are retained.

The first explicit verifier run exited 1 during setup because `bpf_testmod.ko` was absent from its working directory. The original upstream build already produced the required modules in `test_kmods/`; fixture preparation now references that one build through symlinks. `verifier-first-failure/` preserves the original guest output, statuses and the attempted out-of-tree fixture-build failure.

Stock `test_verifier` completed on canonical kernel `7647a62dea39`: **527 passed, 264 skipped, 0 failed**, exit code 0. `verifier-passed/` retains its complete output, kernel log and fixture-build log. Those are the stock suite's own categories; full `test_progs` retains the separate compile failure above.

Coordinator 03:16Z follow-up: the canonical runtime BTF omits SMC under its
existing configuration. A compile-only metadata object from the same kernel
headers, with SMC defines confined to that object, supplies optional SMC
test-header declarations. The canonical kernel feature configuration and
stock test sources stay unchanged; runtime CO-RE uses the canonical BTF.
The resulting header passed the original SMC failure. The next build found
implicit kfunc auxiliary arguments; the generated declarations now apply
the source registration's `KF_IMPLICIT_ARGS` convention. Earlier build
failures and the SMC header diff remain in the result directory.

The next stock build reached `verifier_ldsx.c`, whose `addr_space_cast`
assembly is rejected by LLVM18. LLVM20 from the configured Ubuntu package
source compiled that exact object successfully (`ldsx-llvm20.log`). The
selftest-only entry now selects LLVM20; existing native/B verification and
benchmark compiler paths retain LLVM18. `llvm18-asm-failure/` and the package
installation logs retain the preceding failure and setup.

The LLVM20 build reached skeleton generation and then the upstream module-copy
rule encountered the existing module symlinks (`cp`: source and target are the
same file). The five fixture modules already built against this canonical kernel
also served the passing test_verifier run. The build now reuses those five targets
with make's `-o`, preserving one build per module and the existing symlink paths.
`module-copy-failure/` retains the full failed attempt.

Full stock `test_progs` build completed with exit code 0; `build-passed/` retains the complete incremental build, compiler version and revisions. The stock suite is now running in canonical x86 KVM at raw `test-progs-run/`; its final totals remain pending.
