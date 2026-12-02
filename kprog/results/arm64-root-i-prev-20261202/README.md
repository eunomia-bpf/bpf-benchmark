# arm64 root i-prev: root i with the May/June P of OTel, Cilium, Tetragon and Katran (task rootiprev, 2026-12-02)

Operator 2026-12-01 18:4xZ: "arm 继续跑如果慢了的话, 代码要回退到之前的版本, 快的不用回退. 现在开始只允许数字增加, 不允许减少. 如果在正常波动范围内不管."; "你要和之前的 56 月份跑的对比."; 22:5xZ "不需要完全按照 05/29".
No guest and no timing run was made.

## 1. The root

- Location: `/workspaces/kprog-raw/arm64-root-i-prev-20261202` (a guest root directory like `.cache/qemu-arm64-root`; 7.1 GB on the PVC, of which `artifacts/user/post-b-cache` (5.2 GB) is a hard-link tree of root i's, as in `arm64-prev-version-20261201`).
- Script (committed 65515643d8 before it ran): `build_root_i_prev.py`. Root i = `.cache/qemu-arm64-root`, checked against `bench-path-diff-20261201/root-i-build/result.json` before and after the copy (119 P hashes, native-link ee0b05a2, loader 691b851b). Root i was only read.
- Native P (`artifacts/user/native-bpf/arm64/<app>/`, objects and manifests) from `/workspaces/kprog-raw/arm64-prev-version-x26-root-20261201` (root B of `kprog/results/arm64-prev-version-20261201`: `vendor/bpf` of bd6fae74be built with `-ffixed-x26`):

| app | P source | files (objects + manifest) | object bytes |
|---|---|---|---|
| OTel (`otelcol-ebpf-profiler`) | root B | 2 | 2269952 |
| Cilium | root B | 9 | 2841744 |
| Tetragon | root B | 89 | 104367672 |
| Katran | root B | 5 | 109896 |
| BCC | root i (unchanged) | 9 | 10770704 |
| Tracee | root i (unchanged) | 4 | 12745368 |

- Receipt: `receipt/native-bpf-arm64.sha256` (sha256 of the 119 files under `native-bpf/arm64`, tree id 2fc784dc7ae8), `receipt/result.json` (per app: files replaced, none only in one side, objects equal to root i: 0 in the four swapped apps; the keys `root_h*` in that file name root i, the script's source root).

## 2. Root against root i

`root-diff-vs-root-i.txt`: `rsync -rlpcni --delete --exclude=/artifacts/user/post-b-cache/ <root i>/ <root i-prev>/` (checksum compare of every file, post-b-cache excluded because it is hard-linked to root i's). It lists 103 files, all under `artifacts/user/native-bpf/arm64/{cilium,katran,otelcol-ebpf-profiler,tetragon}/` (Cilium 8 objects + manifest, Katran 4 objects, OTel 1 object, Tetragon 88 objects + manifest). Every other file of the root is byte-equal to root i's, among them `usr/local/bin/native-link` ee0b05a27c8c07fd..., `usr/local/lib/bpfrejit/libnative_loader.so` 691b851b2ffe94fa..., the runtime, the kinsn/native-lab modules under `artifacts/` and `lib/modules`, `native-bpf/arm64/{bcc,tracee,kprog-perf-context-lto}`.

## 3. Link check (offline)

`link_check.py` (first version 7c92185aa9; the committed version of the run is the later commit that updates it) runs the guest root's own `native-link` (the arm64 binary, under `qemu-aarch64-static -L <root>`) in the loader's two invocations of `invoke_native_link` (`native_loader.cpp`): `--mode proof` on the staged `.native.o` with the manifest's symbol, then `--mode kernel` on the proof object with `--output-relocs/--output-map-patches/--output-abi/--link-plan`. Every entry of each app's manifest is linked.
- Stand-in for the guest's companion (the link plan the loader writes from the guest's kallsyms and maps): helpers = the loader's `kSupportedHelpers` names plus every symbol the proof object calls (CALL26/JUMP26) plus the arm64 offsets of `native_loader_link_schema.hpp`, with fake addresses; `__native_prog_type` = 1; maps = the proof object's other undefined symbols, fake addresses; no lookup sites, update sites or const values.
- Manifest entries without a `symbol` (the loader takes the name from the program's BTF): every function symbol of the object that starts with the 15-character program name is linked.
- Results, `link-check-prev.tsv` (root i-prev, 211 entries: OTel 26, Cilium 89, Katran 3, Tetragon 93): 211 of 211 link in both modes, none fail. Control, `link-check-root-i.tsv` (root i, same linker and plan, 349 entries incl. BCC 29 and Tracee 113): 349 of 349 link in both modes.
- Not covered by this check: the lookup/update-site and const-value parts of the plan, which come from the guest's loaded maps; the loader's per-program matching of the manifest entry (`prog_type`, `source_map_prefix`, helper conditions) against the running program; load into the kernel and run.
