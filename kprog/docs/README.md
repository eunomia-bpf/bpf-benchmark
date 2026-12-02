# kprog

kprog studies native whole-program execution with an eBPF program that models
the native instruction stream for verifier analysis. The current simulator and
proof artifacts cover the workload-derived x86-64 and AArch64 subsets; they do
not establish fidelity for either complete ISA.

| Need | Start here |
| --- | --- |
| Design and trust boundary | [design.md](design.md) |
| Open work, owners and status | [todo.md](todo.md) |
| Evaluation, results, and raw artifact manifest | [evaluation.md](evaluation.md) |
| Simulator and native loader code | [`kprog/`](../README.md), including `x86/`, `arm64/`, `formal/`, `loader/`, and `libnativeloader/` |
| Current paper | `docs/kprog-simulator-in-ebpf/` (submodule; initialize it to read the paper) |
| Older plans and experiment notes | [archive index](archive/README.md) |

From the repository root, build the x86 proof object with
`make -C kprog/x86 build` and the AArch64 proof object with
`make -C kprog/arm64 build`. Check the Lean contracts and host cross-checks
with `make -C kprog/formal check`. Run the repository's VM-backed smoke
and benchmark entrypoints with `make selftest`, `make micro`, and `make corpus`
(set `PLATFORM=aws ARCH=arm64` for AWS AArch64). The architecture-specific
READMEs under `kprog/` describe their direct smoke targets.

Per-program stock-verifier checks use `kprog/verify/` on both architectures.
`requests.py OUT.tsv APP=RUN_ID ...` collects recorded x86 requests;
`requests.tsv` has nine tab-separated fields: run, app, post, entry, native
object, metadata, recorded verdict (1/0), expected attach type, attach BTF id.
Recorded request tables, including arm64 tables, use this same format.
From the repository root, with absolute paths for `REQ`, `RUN`, and `SCRATCH`:

```sh
python3 kprog/verify/inner_shapes.py "$REQ" "$RUN/inner"
python3 kprog/verify/gen.py "$REQ" "$RUN/gen" "$SCRATCH" 2
REQ="$REQ" INNER="$RUN/inner" CPUS=16-19 VCPUS=2 MEM=8G sh kprog/verify/run_guest.sh 2 "$RUN/gen" "$RUN/verdicts"
```

For arm64 generation, set `ARCH=arm64 KERNEL_BTF=/absolute/path/to/kernel.btf`
on the `gen.py` command. Load those objects with `run_guest_arm64.sh`, setting
`VERIFY_B` to the arm64 verify-b binary. Keep requests, generation logs, B
objects and verdicts under `/workspaces`; put compiler scratch under
`/var/tmp/kprog-tmp`. `gen.py` acquires the generator lock per request.
`groups.py RUN VERDICTS_DIR OUT_DIR [GEN_DIR]` summarizes a run whose request
table is `RUN/requests.tsv`. `recorded.py` selects the runs' retained B objects
for a fidelity control after a verification-tool change.

The result summary and exact dataset paths are in [evaluation.md](evaluation.md).
Raw run artifacts remain under `micro/results/` and `corpus/results/`; local
simulator proof records remain under `kprog/x86/results/` and
`kprog/arm64/results/`.

## Writing and research skills (reference)

`vendor/academic-writing-skills` (yunwei37/academic-writing-skills) holds the writing and research skills, with the operator's repeated general rules merged in. It is reference material, applied with judgment and not enforced (operator, 2026-11-14: "作为参考但是不需要强制执行", "你也可以看看这个 skills 是不是有价值, 可以不需要严格遵守"). kprog's own rules stay in AGENTS.md, kprog/docs/todo.md and COORDINATION.md.
