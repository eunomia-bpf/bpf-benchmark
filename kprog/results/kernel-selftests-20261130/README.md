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
