The coordinator's 2026-11-30T03:16Z item 4 requests the kernel C selftests
through the five-step path again. The generic compiler and resource producer
are resumed from `273bf8e771^:kprog/selftests/`, using the canonical selftest
header and current loader/linker/module paths in the sole checkout. Native
compilation retains the earlier x86 flags; upstream BPF companions use LLVM20
for the current kernel test assembly. Complete diagnostics remain in the table.

`compile` enumerates every annotated program and compiles the C entries. Inline
BPF assembly stays in the stock test_progs suite. `executor` builds the libbpf
TEST_RUN client. `run` submits every compiled C entry in one canonical x86 KVM
guest on CPUs16–19 under imageSH. The service uses its existing submitted-native
mode: B rejection ends that submission, and accepted P is installed. Positive
annotations also receive a TEST_RUN attempt; its actual status is retained.
Negative annotations supply verifier rejection cases. Installed-stage agreement
and actual native execution counts are reported separately.

Canonical native products: `/workspaces/.agent-state/kprog-ck/kernel-native-selftests`.
Raw guest/service outputs: `/workspaces/kprog-raw/perf/five-step-selftests-20261130`.
This is functional verification. Benchmark settings and performance remain frozen.
