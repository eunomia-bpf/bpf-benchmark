# Verified-path kernel limits, 2026-11-30

Following coordinator 2026-11-30T00:41Z item 1 (plus the 00:42Z selftest addition).
Performance remains frozen at its recorded version; this work reads verification
evidence and changes only the two explicitly authorized kernel configuration values.

`make -f kprog/results/verified-limits-20261130/Makefile measure` reads retained
service archives under `/workspaces/kprog-raw/{verified,perf,omp}`, plus published
ARM guest archives whose raw service archive was retired during root replacement.
Every request carrying `simulator-failure.json` contributes its rejection and B
objects. Source archive/member and original entry symbol identify each row.

The processed count in a complexity rejection is censored by the current limit;
it is not the program's eventual successful verification cost. For stack needs,
the reader records both the first rejected R10 offset and the deepest emitted
R10 access or explicit copied-frame-pointer-plus-immediate address in the complete
B object. The latter is per frame, not a call-chain analysis. Historical captures
and duplicate requests remain separate evidence. Neither a limit change nor this
offline census establishes acceptance; the rebuilt-kernel runs must establish it.

The census finished on 2026-11-30 at 00:53Z: 344 service archives, 2,937
requests, 1,383 simulator failures (1,222 x86 and 161 arm64). The evidence
includes historical attempts and duplicates; these are not unique-program
coverage totals. `inventory.json` identifies all inputs, and `rejected.jsonl`
contains each failure's measurements and original archive/member locator.

| Measurement | x86 | arm64 |
|---|---:|---:|
| Largest complete emitted B frame | 2,200 B | 1,288 B |
| Largest first-rejected stack offset | 2,104 B | 1,096 B |
| Largest processed count among complexity refusals | 1,000,001 | 198,596 |

The largest x86 frame is Tracee `trace_security_socket_accept`, request 71
in both `classfg-20261124T070800Z` and `checked-corpus-20261125-kdata4`.
The largest ARM frame is Tetragon `generic_kprobe_process_event`, request 10
in `guest-20261127T181144Z`. Full locators are in `measurement-summary.json`.

Set `MAX_BPF_STACK` to 4,096: the next power of two above the measured maximum,
with 1,896 bytes of headroom. Set `BPF_COMPLEXITY_LIMIT_INSNS` to 16,777,216:
16 times the next power of two above the censored processed maximum. This is
an explicit initial budget, not a measurement of total eventual work. Recheck
every program and retain any remaining limit refusal; further need must be
measured on the rebuilt kernel. Verifier and JIT logic stay unchanged.

ARM's two complexity refusals are a separate class: `execve_send` (198,596
processed instructions) and `generic_kprobe_process_filter` (133,973) both
report `The sequence of 8193 jumps is too complex.` Their original logs are
in `guest-20261127T181144Z/tetragon-outcome.json`. The two authorized define
changes do not increase this separate jump-sequence limit. Resolve remaining
classes in the common verified generation/loading path during item 4.

`make -f kprog/results/verified-limits-20261130/Makefile rebuild-kernels`
replaces both canonical kernel builds and their verified/image modules under
the image lock. It delegates to the existing kernel recipes, leaves kernel
configuration and compiler flags as recorded, and writes phase logs under
`/workspaces/kprog-raw/perf/verified-limits-20261130/rebuild`. Runtime image/root
replacement and actual acceptance checks remain subsequent work.

A recursive kernel `make -n` preflight at 00:55Z unexpectedly executed link/BTF
recipes in the existing x86 output directory. Stopped only that owned invocation
and its exact descendants (recorded in `dry-run-stop.json`); no ARM command or
guest/image run started. Final x86 and ARM `vmlinux` mtimes remained November 26;
temporary links/modules may have changed. The canonical rebuild below replaces
them. Full 26,933,512-byte preflight log remains in the raw directory. Shell syntax
and the record Makefile dry run pass; future actual rebuild uses the image lock.

Rebuild 2920584 ended at 01:01Z with exit 2 before ARM started. The stock
header `include/linux/bpf_verifier.h:346` asserts
`INSN_F_SPI_MASK + 1 >= MAX_BPF_STACK / 8`; its six-bit mask is 0x3f and
history flags occupy bits 9-11. Hence its unchanged representation permits
at most 512 bytes. A 4,096-byte frame needs nine slot-index bits. Removing
the assertion or changing only the mask would not preserve that representation.
The exact-two-defines order cannot build this source with the requested stack
increase; reported the concrete constraint in shared COORDINATION.md. Verifier
and JIT source are unchanged and existing runtime images remain unchanged.
`rebuild-failure.json` retains the assertion excerpt. Separately repaired the
observed zero-byte regular `/dev/null` back to character device 1:3, mode 0666;
`dev-null-repair.json` records the before/after metadata. No rerun was launched.

While the kernel representation constraint is unresolved, prepare raw-data
preservation for the ARM root's eventual replacement:
`make -f kprog/results/verified-limits-20261130/Makefile preserve-arm-root`.
This reuses the committed root-preservation script and its byte comparisons,
under image SH, without booting ARM or altering the root. The new capture is
`loader-phase-diagnostics-20261129/arm-root-before-verification-20261130/`.
The current root contains six functional captures written after the previous
preservation; retain these and root control files before a future refresh.
Preservation alone does not prepare a rebuilt kernel/image or establish ARM
verified-path coverage. The old TCG control files are archived as evidence only.

ARM preservation completed at 01:27Z: 37 files (817,641 uncompressed bytes)
and two symlinks archived, all members byte-equal; 153 additional files match
persistent host copies. The latter includes all 36 files of the six current
functional captures. Archive and exact locators are committed in the capture
directory above; the root and its originals remain unchanged.

The read-only `arm-root-preparation.json` identifies a packaging gap: this is
an ordinary native root, with no kprog service/generator tree, registered
module path, or trusted-loader CLI at the active verified entry paths. Its
installed native-link and loader library are present. The packaged module
comes from `perf/direct-native`; it has the same bpf_arm64_native_lab name as
the registered module but does not provide the service endpoints. A future
verification startup must load the matching registered module in its clean
guest. Prepare kprog runtime sources/headers and the trusted-loader CLI in the
existing root/image; the existing installed linker can be referenced without
creating another linker build. Native-simulator compiler/layout options removed
in af28a8bb8 are no longer dependencies of the verified service. This is a
concrete packaging inventory, not a complete dependency closure or a ready ARM
verification image; no ARM executable or guest was run during inspection.

Coordinator 2026-11-30T02:11Z A/B supersedes the blocked 4096-byte stack
selection: kernel `7647a62dea39` restores 512 and sets pending-state limit
65,536, retaining 16M processed instructions. This is four times the next
power of two above the censored 8,193 refusal, a provisional headroom choice
until new verdicts establish actual need. History masks, bitfields, assertions,
verifier logic and JIT stay as they were. `selection-0211.json` records the
choice; the old selection and failure logs remain intact. The canonical
x86/ARM64 kernel/module rebuild runs as PID 2962982, logs in persistent
`rebuild-0211/`; image packaging and acceptance have not completed.

Order C uses existing `BPFREJIT_CORPUS_REJIT_TIMEOUT` and
`BPFREJIT_CORPUS_APP_TIMEOUT`. The verification-only harness now defaults
them to 21,600 and 23,400 seconds, including when Make exports empty values;
explicit nonempty settings remain effective. The longest retained full
controller span is 17,737 seconds, including work beyond loadtime. Driver
parsing confirms the selected values and unchanged generic defaults
900/1800. This requires no corpus driver or benchmark setting change.
`verification-budget.json` retains the exact historical controller paths.

The matching-sysroot offline replay of the two ARM branch-state cases runs
as PID 2978012 (`sysroot-replay-launch.json`). Neither its generation nor the
kernel rebuild is an application acceptance result. Class F still needs a
common off-stack B representation; image packaging, both-ISA six-app
verification and kernel test_verifier/test_progs remain open. ARM execution
uses Spark KVM only; no TCG or timing ran in this step.
