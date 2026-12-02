Per-program units, arm64, 2026-12-01. Runner: kprog/units/run_units.py (collect-arm64, run).
Requests: 56 unique (P, entry, context) taken from the 92 kprog-verdicts evidence dirs of arm64-spark-run14
(cilium 27 unique of 56 loads, bcc 23, otelcol-ebpf-profiler 6 unique of 13). P and context are the recorded request.native.o / metadata.json.
Producer: bundle = package_service.py output of the tree at bundle-source-commit (vendor/libbpf from the submodule checkout),
native-link and sysroot from .cache/qemu-arm64-root, BTF = image-btf.bin (sha256 7480b3e2...), packet-bounds from runner/build-llvmbpf (sha256 ac82f8c4...).
results.tsv: per-unit status, seconds (6 workers on cpus 6,12-15,20, nice 10), cache key. Cache: /var/tmp/kprog-tmp/units/cache.

The runner above records the producer of these retained results. Current per-program checks use `kprog/verify`, as described in [the verification instructions](../../docs/README.md).
