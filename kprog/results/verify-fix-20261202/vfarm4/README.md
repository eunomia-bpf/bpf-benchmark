# arm64 per-program verification continuation

The check 6 request set contains 349 requests: 325 have P and 24 have no recorded P.
At continuation, 289 recorded-B loads had completed: 123 accepted and 166 refused;
all 289 matched their check 6 verdicts. The HEAD generation directory held 42
completed records. Its 42 cache keys match the committed-source snapshot
`d046ba65a7b1635b662806e5da7563f742a91f26` used for the remaining generation.
The 325 requests have 232 distinct complete generation cache keys. Each request
receives a separate kernel load, including requests that share a generated B.

`verify_b.cpp` links with `--wrap=bpf_prog_load` to select `BPF_LOG_STATS` (4)
for its verification-only loads. The stock kernel writes errors and closing
statistics to the existing log buffer. Instruction/state traces are omitted.
The B bytes, maps, load attributes other than log level, kernel and loader
library remain the recorded inputs. `build-verify.sh` is the cross-build command;
`build-verify.log` records the resulting binary digest.

Kernel evidence: `include/linux/bpf_verifier.h` defines
`bpf_verifier_log_needed(log)` as `log && log->level`; `kernel/bpf/log.c`
uses it in `bpf_verifier_log_write`; `kernel/bpf/verifier.c` gates the
instruction/state traces on `BPF_LOG_LEVEL`. This kernel's complexity limit is
16,777,216 instructions. Sampled running control guest PCs resolved to
`print_insn_state`, `check_cond_jmp_op`, `vsnprintf` and copy-to-user routines.
The raw samples and continuation logs are in
`/workspaces/kprog-raw/verify-arm64-20261202/`.

The verification kernel Image MD5 is `065adde5e59bd2c7e5849a33265ac514`.
Host generation and guest loads use lab CPUs 16-19.
The recorded-B fidelity control and generated-B baseline continue in that raw
directory; the completed tables will be stored under
`kprog/results/verify-baseline-arm64-20261202/`.
