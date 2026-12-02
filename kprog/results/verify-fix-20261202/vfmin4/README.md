# Unbounded map-offset group, 2026-12-02

B generation source: `b0850a64929cce5b111f5c905b38444d384e96b5`. Shared compiler: `runner/build-llvmbpf/native_loader/packet-bounds`, SHA-256 `a88dada8d3d0be4d53d2f05503920b6b3d4a0163d4265ca1c25941012b776c00`. The 94 source manifests are byte-identical; `source-identities.json` records them. Generation and stock-verifier loads use `kprog/verify`, with real map shapes from `/workspaces/kprog-raw/verify-baseline-20261202/inner`.

The baseline is `13fc4267d6` (`kprog/results/verify-baseline-20261202`). The same 94 requests have the following outcomes:

| Application | Baseline unbounded min | Current unbounded min | Accepted | Scalar memory access refusal | B stack-frame refusal |
|---|---:|---:|---:|---:|---:|
| OTel | 5 | 0 | 4 | 1 | 0 |
| Tracee | 53 | 0 | 0 | 50 | 3 |
| Tetragon | 36 | 0 | 0 | 36 | 0 |
| Total | 94 | 0 | 4 | 87 | 3 |

Production changes in this task: 0. `target-sites.tsv` records every request, its current error, B instruction, and available generated-C/native source location. B compiler spills carry source locations; the three frame refusals are generated B stack writes.

The three B-frame refusals are `kernel_write_magic_return` and `vfs_write_magic_return` at offset -520, and `vfs_writev_magic_return` at offset -584. The next groups are the 87 scalar memory accesses and these three B frames.

`target-objects.tsv` binds the P, map metadata, B and proof object to their SHA-256 digests. Identical native bytes, entry and metadata share a generated B; every request has its own stock-verifier load and retained verdict. `target-raw.tar.gz` contains the request list, generation commands and receipts, and all 94 verifier logs. B objects remain under `/workspaces/kprog-raw/verify-fix-min-20261202/gen-vfmin4`.

The full 388-program generation and verification continues in that raw directory. Its results will be recorded here when complete.
