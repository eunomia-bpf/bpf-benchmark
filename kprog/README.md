# kprog (NativeBPF): Simulator-Verified Native Kernel Extensions

This directory holds the **kprog / NativeBPF** implementation: dual-ISA x86-64 and AArch64
CPU simulators, load-time specializer and four verifier lowering passes, trusted native
loader/linker, formal Lean 4 proofs, hardware differential fidelity suite, and per-application
reproduction harness.

Start here:
- **OSDI draft paper alignment & full results:** [docs/evaluation.md](docs/evaluation.md) and structured ledger [results/osdi-paper-summary.json](results/osdi-paper-summary.json) (verify without a VM via `python3 kprog/tools/verify_paper_alignment.py`)
- **Design & trust boundary:** [docs/design.md](docs/design.md)
- **Build, verify, and benchmark commands:** [docs/README.md](docs/README.md)
- **Per-application source catalog & reproduction runner:** [apps/README.md](apps/README.md) (`./kprog/apps/run.sh`)
- **Formal verification (`ClightRefinement` & OSDI snapshot provenance):** [formal/README.md](formal/README.md)

Current layout:

- `x86/`: x86-64 simulator headers, specializer, and verifier lowering passes (`72` operation tokens).
- `arm64/`: AArch64 simulator headers, specializer, and verifier lowering passes (`74` operation tokens).
- `verify/`: per-program unmodified Linux verifier census and guest verification harnesses (`requests.py`, `gen.py`, `run_guest.sh`, `run_guest_arm64.sh`).
- `apps/`: per-application catalog, manifests, and unified reproduction runner (`./kprog/apps/run.sh`) for Katran, BCC, OpenTelemetry eBPF Profiler, Cilium, Tetragon, and Tracee.
- `formal/`: Lean 4 verification tree (current `ClightRefinement` against `x86lean` and `LNSym`, plus provenance pointer to the 2026-11-09 `2,065`-theorem OSDI draft snapshot).
- `fidelity/`: hardware differential suites and synthetic scaling probes (`scale_probe.c`, `run-arm64.sh`).
- `libnativeloader/` & `trusted_loader.cpp`: native linker (`native-link`), shared loader library, and kernel-backed trusted specialization daemon (`trusted_service.py`, `trusted_generation.py`).
- `tools/`: zero-VM paper alignment checker ([`verify_paper_alignment.py`](tools/verify_paper_alignment.py)).
- `test/`: workload-derived native and BPF test programs.

Raw benchmark results live under `micro/results/`, `corpus/results/`, and `kprog/results/`.

### Readonly object identity at the proof/native boundary

Native-link kernel mode accepts `--output-data-layout PATH` and writes
`{"version":1,"objects":[{"native_symbol":"…","offset":0,"size":120}]}`.
Offsets address the final linked native blob; sizes describe complete objects,
without instruction relocation addends. Repeated references share one entry.
Distinct objects retain distinct identities even when their bytes are equal.
Proof mode carries canonical object keys in ELF symbols and rejects this
kernel-only output option.

Both proof generators emit one `.rodata.native.N` DATASEC/map per private
readonly object and a `.native_lab.rodata` JSON section (version1). Each record
contains `proof_section`, `proof_symbol`, `native_symbol` and `size`. The BTF
variable starts at offset0 and spans the map value. This metadata connects the
proof object to the canonical native object; byte searching cannot establish
that identity. See the dated application coverage results for the paired
x86/AArch64 relocation regressions.

Kernel-mode ARM linking also accepts `--output-environment-layout PATH`,
writing `{"version":1,"sites":[{"source_pc":16,"offset":20,"width":8,"release":true}]}`.
Each source proof byte PC maps to the exact final STXR/STLXR instruction after
helper expansion. Width/release are checked against that final word; source
PCs are unique/aligned and fit the signed32 marker payload. This ARM-only
sideband supplies instruction identity for bound environment witnesses and
does not alter native instructions. Proof mode rejects the sideband.

### Kernel-backed trusted specialization

The verified route submits native ELF bytes, entry and typed context/map metadata
through the kernel's `native_submit` endpoint. The registered service receives
that kernel copy, generates and compiles B, and passes B to the stock verifier;
the JIT emits the same native copy with its resolved relocations. A captured
source program supplies its kernel context and maps. Direct native requests use
source_prog_id=0 and carry object-derived load_context in the copied metadata;
SUBMIT_RESOURCES retains their actual map descriptors. The service obtains map
shapes from those pinned objects. The loader completes the request before closing
its program FD, and applications obtain the result through SUBMIT/WAIT.
The [direct-context receipt](results/kprog_design_only_20261108/native-context/README.md)
records the API, build and native-only replay.

Build/check the shared bridge with `make -C kprog/libnativeloader trusted-service-check`.
`trusted-worker-check` compiles actual BCC native entries without proof siblings;
`trusted-service-kvm` runs the real x86 kernel queue, generation, binding and native
execution control using the existing incremental TV kernel/module. The service CLI
requires its architecture, kernel endpoint, private state directory and trusted
native-link/loader executable paths. Start it before applications; disconnect
fails pending requests. Per-request compressed artifacts and errors are retained.
[Current evidence](../corpus/results/kprog_app_coverage_20261107/trusted-service/README.md)
distinguishes component acceptance from the pending six-application integration.

### Instruction-fidelity evidence snapshots

The November 7 results below identify their actual compiled source snapshots.
Each linked report includes per-form counts, source/binary hashes, commands and
complete mismatch streams. Counts describe the enumerated forms in that report.

| Snapshot | Forms / states | Reviewed comparison |
| --- | ---: | --- |
| [x86 CMP, header 4fe6817](results/kprog_fidelity_20261107/differential/x86-cmp-signed-current/README.md) | 1144 / 1,171,456 | Real CPU/C/canonical: zero differences, zero unavailable forms |
| [x86 RORX, header 47fb5565](results/kprog_fidelity_20261107/differential/x86-rorx-current/README.md) | 4 / 4096 | Real CPU/C/canonical: zero differences, zero unavailable forms |
| [x86 numeric tokens, header 47fb5565 / memory 3ba4bc78](results/kprog_fidelity_20261107/differential/x86-numeric-tokens/README.md) | 32 route/forms / 32,768 | Four tokens, raw/direct entries, real CPU/C/canonical: zero differences |
| [ARM core, header c21833de](results/kprog_fidelity_20261107/differential/arm64-current-core/README.md) | 807 / 826,368 | QEMU/C/canonical: zero differences, zero unavailable forms (later expanded to 926K QEMU cases + 509K / 497 forms on physical NVIDIA DGX Spark silicon in the OSDI draft; see [docs/evaluation.md](docs/evaluation.md)) |

The focused RORX result checks the four existing register/memory forms at
32/64-bit widths and immediate 7. It does not relabel the older 1144-form CMP
snapshot as a full run of the newer RORX source. The earlier dated result
directories retain their original source attribution and failure history.

The [generic memory-load mechanism check](results/kprog_fidelity_20261107/differential/x86-load-width/README.md)
covers the BPF-only narrow-load casts separately: both source versions, 35 forms
and 286,720 inputs each, with zero differences between compiled BPF JIT,
host CPU loads and an independent byte oracle. This is supporting mechanism
evidence; kernel acceptance and the generic safety theorems remain separate.

The existing hardware-only script now defaults to the reviewed ARM core
static artifact above. The coordinator runs it on a real AArch64 host:

~~~sh
sh kprog/fidelity/run-arm64.sh
~~~

QEMU agreement is kept separate from real hardware evidence. These sampled
observations support O1. Safety must follow for every program from generic
per-operation refinement, per-token specialization and binding theorems, and
preservation of each native-link transformation, composed through
Composition.lean. The formal lanes develop these universal theorems;
historical program-specific proof files remain frozen in the archive.


Native requests can carry live map capabilities through SUBMIT_RESOURCES. The
kernel retains each referenced object in the immutable capsule alongside source
maps; common service MAP queries supply actual identities, shapes and inner
templates. The authenticated worker uses those pinned resources for native
alias binding, including native references beyond the source map set.

### Trusted compiler memory

[`trusted_compile.py`](trusted_compile.py) transports fresh compiler jobs from a registered specializer through its private shared request directory. The Workspace host runs the same Clang/BPF flags and records source/object identity plus wall time, CPU time and peak RSS. Native generation, kernel verification and generation binding keep their existing flow. The runtime owns one broker process and closes it when its application cohort ends. Completed controls and whole-application resource receipts are under [`trusted-host-compile`](../corpus/results/kprog_app_coverage_20261108/trusted-host-compile/README.md).
