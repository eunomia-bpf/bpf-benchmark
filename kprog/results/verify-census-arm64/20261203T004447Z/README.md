# arm64 census preflight 20261203T004447Z

Status: blocked before generation. Observed master: `263d89b24538e54a598021194912352163fe3aad`.
Verification-tool revision: `90eb95b995f2dd20e4f33995d7b83b62bc32ca9f`.
The retained 12-02 baseline has 349 requests, 325 with P and 24 with no P.
Its generated-B verdicts record 148 accepted programs.

| Application | Baseline accepted / with P | Census accepted |
|---|---:|---|
| bcc | 22/23 | unmeasured |
| cilium | 10/27 | unmeasured |
| katran | 1/1 | unmeasured |
| otel | 4/6 | unmeasured |
| tetragon | 49/114 | unmeasured |
| tracee | 62/154 | unmeasured |
| total | 148/325 | unmeasured |

The shared tree has uncommitted changes in `kprog/arm64/trusted_specializer.py`
and `kprog/trusted_service.py`. These are the armfix4 loop-exit backend and its
source-identity dependency, owned by the existing `armfix4/window.sh` process
(PID 347313). Its generation process is PID 375825; its recorded phase is
`application-generation`. The raw patch and process observation are retained
under `/workspaces/kprog-raw/acensus/` and identified by `preflight.json`.

The census requires B newly generated at one master commit. Shared-tree
generation at this observation would include the uncommitted backend.
This preflight generated 0 programs and performed 0 verifier loads.
`NA` in `counts.tsv` denotes an unmeasured census count. All 325 with-P
requests remain pending; there is no transition or turning-commit claim.

Next: after the existing owner commits or restores its changes, generate with
the shared tree's `kprog/verify/gen.py`, retain each source identity, perform
one per-program stock-verifier load of each new B, compare against the
baseline, and attribute changed verdicts to intervening generator commits.
The current writer and its source files are preserved.
