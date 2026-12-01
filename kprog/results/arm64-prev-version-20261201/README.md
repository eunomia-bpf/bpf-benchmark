# May/June arm64 code version per app, as a root (coordinator task, 2026-12-01)

Operator 2026-12-01 18:4xZ: "arm 继续跑如果慢了的话, 代码要回退到之前的版本, 快的不用回退. 现在开始只允许数字增加, 不允许减少. 如果在正常波动范围内不管." and "你要和之前的 56 月份跑的对比."
No guest and no timing run was made for this record.

## 1. The runs and their code version

`runs.tsv`: every May/June arm64 run of BCC, Cilium, Katran, OTel and Tetragon (29 rows from `kprog/results/timing-history-20261127/all-runs.tsv`): run id, app, eBPF ns, native ns, per call, the first commit (from 9f3855f6fa on) holding the run's results, and whether `vendor/bpf` in that commit is the tree of bd6fae74be (tree ef02ce43a6b8).

Code version of the runs:
- `arm64_qemu_corpus_recorded_20260530_*` runs: results first committed in bd6fae74be (2026-05-30 12:14 -0700); QEMU, 10 s, 1 sample, command `PLATFORM=qemu ARCH=arm64 BPFREJIT_SHIM_NATIVE_LOADER=post SKIP_REJIT=norejit make corpus` (plan record `kprog/docs/archive/arm64_native_kernel_all_apps_plan_20260529.md`, phases 91 to 100). The runs sit between f28ffb3716 and bd6fae74be; the tree of the commit that holds the results is the one recorded here.
- `aws_arm64_corpus_20260605_*` / `_20260614_*`: AWS arm64 (t4g), 3 x 180 s; results first committed in d010561652 / 9e901f868d. `vendor/bpf` is the same tree as bd6fae74be (identical in f5aed4c468, the last code commit before the 06-14 runs).
- How P was built then: `vendor/bpf/Makefile` of that tree, `make ARCH=arm64`: clang-18 `--target=aarch64-linux-gnu -O3 -g -fPIC -c -DMICRO_NATIVE -D__TARGET_ARCH_arm64 -fomit-frame-pointer -mtune=neoverse-n1 -mgeneral-regs-only -mno-outline-atomics -fno-stack-protector -fno-asynchronous-unwind-tables -fno-unwind-tables -fno-jump-tables -fno-optimize-sibling-calls -mllvm -switch-to-lookup=false` with `native_compat.h` (Katran: its own flags without the header).
- How it was loaded then: the shim replaced each program through the native loader (`post`), which loaded the per-program `<object>.<symbol>.proof.o` made by that tree's native-link `--mode proof` at image build time, and linked it with native-link `--mode kernel`.

Best May/June per call per app (numbers only), and the version it ran:

| app | best run | per call (eBPF / native ns) | commit with the run's results | run 8 |
|---|---|---|---|---|
| BCC | arm64_qemu_corpus_recorded_20260530_vmclock_000004_674568 | 1.030 (5747.6 / 5578.6) | bd6fae74be | 0.971 |
| Cilium | aws_arm64_corpus_20260614_055518_602472 | 4.745 (2738.8 / 577.2) | 9e901f868d | 1.020 |
| Katran | aws_arm64_corpus_20260614_090824_742980 | 1.101 (403.9 / 367.0) | 9e901f868d | 0.993 |
| OTel | arm64_qemu_corpus_recorded_20260530_vmclock_000004_656648 | 1.215 (35357.6 / 29106.7) | bd6fae74be | 1.055 |
| Tetragon | arm64_qemu_corpus_recorded_20260530_vmclock_000005_562503 | 1.767 (28997.6 / 16409.2) | bd6fae74be | 1.435 |
| Tracee | highest May/June 0.341 (qemu); run 8 is 1.645 | - | - | 1.645 (stays on the current code) |

All five versions have the same `vendor/bpf` tree (ef02ce43a6b8), so one build of that tree is the P of all five apps.
The runs' absolute ns differ by environment (QEMU 10 s on the build host, AWS t4g, Spark Cortex-X925).

## 2. What was built

Scripts (each committed before it ran): `build_prev_objects.py`, `build_prev_root.py`, `compare_p.py`, `runs_table.py`.

- P objects: `build_prev_objects.py` extracts `vendor/bpf` of bd6fae74be (git archive, scratch, removed after the build) and runs that Makefile's own object targets (`ARCH=arm64`, the arm64 sysroot include flags of `runner/mk/build.mk`), 8 BCC, 8 Cilium, 4 Katran, 1 OTel (merged unit objects), 88 Tetragon objects. Staging is the current one: `merge-text.ld` per object and `write_native_manifest.py` with the current `native-<app>` arguments. The proof step of that Makefile is not run: the current loader derives the proof from the staged `.native.o` at load time. Receipts: `objects-receipt/`, `objects-receipt-x26/` (logs, sha256 of the 118 staged files).
- Two variants, because current native-link keeps the tail-call count at `[x26]` and requires P built with `-ffixed-x26` (`native_link/src/main.rs:1471`), and the 2026-05/06 P uses x26 (`p-compare.tsv`: 10 instruction lines in BCC, 447 Cilium, 5 Katran, 1564 OTel, 11362 Tetragon):
  - **root A** (`/workspaces/kprog-raw/arm64-prev-version-root-20261201`): that Makefile's flags exactly as in the 2026-05/06 runs.
  - **root B** (`/workspaces/kprog-raw/arm64-prev-version-x26-root-20261201`): the same recipe plus `-ffixed-x26` (`NATIVE_ARCH_CFLAGS` of that Makefile + one flag); 0 x26 instruction lines in every object (`p-compare-x26.tsv`). Root B follows the requirement of current native-link.
  Receipts of both: `root-receipt/`, `root-receipt-x26/` (`result.json`, `native-bpf-arm64.sha256`: the sha256 of every file under `artifacts/user/native-bpf/arm64`; tree ids 9508c875e3e8 (A) and d05e52b2443a (B)).
- Roots: `build_prev_root.py` copies root h (`.cache/qemu-arm64-root`, verified against `root-20261201h-build/result.json`: the 119 P hashes, native-link ee0b05a2, loader 1b54fef9) with `cp -a` (hard links only for `artifacts/user/post-b-cache`, whose entries are published by rename) and replaces, in `artifacts/user/native-bpf/arm64/{bcc,cilium,katran,otelcol-ebpf-profiler,tetragon}`, the objects and manifests. Everything else is byte-equal to root h (360 files checked): runtime, loader, native-link, kernel modules, service bundle, `tracee/` P, `kprog-perf-context-lto`, qemu-run template. Root h was only read; it is unchanged (hashes re-checked after the copy). The kernel Image and the timing entry (`kprog/perf/one-image-arm64/spark-rotate.sh`) are the current ones. Each root is a directory used as the 9p guest root, like `.cache/qemu-arm64-root`. No image tar was made.
- Same file names in both roots as in root h (9 / 9 / 5 / 2 / 89 files per app incl. manifest).

## 3. Executable comparison of each app's P with root h's

`p-compare.tsv` (root A) and `p-compare-x26.tsv` (root B): per object the executable section bytes, their sha256 (first 16 hex), function symbols, and x26 instruction lines. Totals over the objects of each app (executable bytes root h -> root A / root B, byte-equal objects):

| app | objects | root h | root A | root B | objects with code equal to root h |
|---|---|---|---|---|---|
| BCC | 8 | 8816 | 8192 | 8208 | 2 (capable, opensnoop) |
| Cilium | 8 | 230976 | 253944 | 254728 | 1 (cilium_placeholders) |
| Katran | 4 | 9000 | 9352 | 9352 | 0 |
| OTel | 1 | 359096 | 411196 | 420316 | 0 |
| Tetragon | 88 | 5477508 | 5421440 | 5428952 | 0 |
| Tracee (unchanged) | 3 | 1584876 | 1584876 | 1584876 | 3 |

Function symbols per app: Cilium 94 (root h) vs 97; the other apps have the same counts as root h. Manifests: BCC, Katran and OTel manifests equal root h's; Cilium and Tetragon manifests differ (symbol sets of the objects).

## 4. Not checked here

- Whether the current loader loads these objects and the guest runs them: no guest was run (task rule). Root A needs P without x26 use for current native-link's tail-call frame; root B has it. The current P recipe also adds `-march=armv8-a+lse` (root h) which the 2026-05/06 recipe did not have; neither root adds it.
- The linker and loader of the 2026-05/06 runs (native-link with proof mode, prebuilt-proof loader) are not in these roots; the roots carry the current runtime.
- The 05-30 BCC best run (000004_674568, phase 91) ran before the phase-97 native-link alignment fix; that fix is in the current linker as well.
