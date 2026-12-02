# Per-program verification tool consolidation, 2026-12-02

## Runner and caller inventory

Repository searches covered tracked Python, shell, C/C++ and Makefile sources
under kprog, excluding result data; caller searches also covered tracked docs
and the historical result scripts that named the old runner.

| Runner or caller | Disposition |
|---|---|
| `kprog/units/run_units.py` (160 lines) | Deleted. Its collect-arm64, collect-x86, key and run subcommands had no current source or Makefile caller. Current generation uses `kprog/verify/gen.py`; recorded nine-field request tables are the common input. |
| `kprog/results/arm64-root-h-b-cache-20261201/launch.sh` | Deleted. The six-line packaged-service cache prefill recipe was the only executable caller of the old run subcommand. |
| `kprog/results/arm64-root-h-b-cache-20261201/keycheck.sh` | Deleted. The ten-line helper was the only executable caller of the old key subcommand. |
| `kprog/results/arm64-units-20261201/README.md` | Retains the original producer description and points current checks to `kprog/verify`. |
| `kprog/results/arm64-check6-20261201/complex/README.md` | Retains the original sizing record and points current checks to `kprog/verify`. |
| `kprog/results/drafts-20261201/README.md` | Historical record of the old runner's implementation and checks. |
| `kprog/results/run-ledger-20261201/lost-data.tsv` | Historical process-loss record. |
| `kprog/docs/freeze-open.tsv` | Existing historical authorization row for the deleted file. |
| `kprog/x86/README.md` | Deleted the obsolete active-file row and four command examples for the already-absent `micro-prog/run_micro_sim_batch.py`. Dated result paths and measured numbers remain. |
| `kprog/docs/README.md` | Documents the common request format, generation, inner-map shapes, x86/arm64 guest loading and summaries through `kprog/verify`. |

The remaining `kprog/run_micro_sim_batch.py` builds proof objects and emits
compile metadata. Its four callers are the micro-proofs-build and
kprog-negative-proof-build targets in each architecture's Makefile;
`kprog/fidelity/tcb.py` includes it in the source inventory. It performs no
verifier load. `kprog/fidelity/scale.py` and scale_batch.py measure synthetic
instruction-count sweeps, load/test execution and allocation traces.
`kprog/stock-path/run_safety.py` and guest/safety.sh exercise native safety
fixtures through the service and loader. `kprog/test/native_load_fault/guest.py`
exercises module fault handling. Those distinct build, measurement and native
execution checks retain their callers. The offline audit scripts retain their
record-reading roles.

The executable code delta is -176 lines: one old runner and its two helpers.
The retained per-program implementation is `kprog/verify`.

## Fidelity check

`requests.tsv` contains two rows from
`kprog/results/verify-baseline-20261202/requests.tsv`. `expected.json` retains
the corresponding control-verdicts.tsv records: OTel
tracepoint__sched_process_free accepted, Katran balancer_ingress refused.
After the entry-point cleanup, `recorded.py` selected the original B objects;
`inner_shapes.py` resolved Katran's inner-map templates. One stock-verifier
load per request ran through `run_guest.sh` and `verify_guest.py`, with two
vCPUs and two workers on host CPUs 16-19. No B generation was needed for this
verification-tool fidelity control. Raw selection metadata, inner-map shapes
and per-request verdicts are at
`/workspaces/kprog-raw/verify-tool-consolidation-20261202/`.

`syntax.log` records Python compilation of the retained verification scripts
and bash syntax checks of both guest wrappers and the arm64 init.
`source-commit` records the tree head when this change began.

Result: 2/2 verdicts match the retained controls. OTel accepted 1/1 before and 1/1 after; Katran accepted 0/1 before and 0/1 after. `comparison.json` records the comparison and verdict-file digests; `verdicts.tar` preserves both JSON receipts and complete verifier logs. BCC, Cilium, Tracee and Tetragon were not loaded in this two-request check.
