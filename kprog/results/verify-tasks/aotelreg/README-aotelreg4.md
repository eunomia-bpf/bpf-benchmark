# Arm64 OTel candidate: one-function layout and acceptance

At base `e1aa15a256f751a1c54c12aedc3d1666849561eb`, the generator candidate combines the saved C stack-address lowering with internal linkage for the byte-copy routine. Clang omits that routine when unused. The emitted post-4PVpCs B has one ELF function, one function-info record, zero local calls, and 9,025 executable instructions. The preceding candidate had two ELF functions and two records, including an unreferenced 42-instruction function.

One newly generated B was loaded once on the existing Spark1 arm64 KVM kernel. The stock verifier accepted post-4PVpCs after 5,597 processed instructions, with stack depth 304. The load command and guest exited 0. Verification-tool commit: `7af777daa2130dff6b77289e410a0e3e1cdbb473`. The kernel and verify-b hashes were checked on Spark after the load and match the identities recorded here.

| Application / requests | Retained before | This step after | New loads |
| --- | --- | --- | ---: |
| OTel / post-4PVpCs | refused, 0/1 accepted | accepted, 1/1 | 1 |
| OTel / post-BxGDlf, post-J5lN5l, post-NVpahW, post-Zr7Phr, post-drFfWH | accepted, 5/5 | not loaded in this step | 0 |
| Tracee / post-1Pr8DN, post-tEHD9B | refused, 0/2 in atrlimit7 | not loaded in this step | 0 |

The retained OTel application baseline is 5/6. This bounded step establishes one request gain; application-wide acceptance remains for the master census. Production changes landed: 0. The unlanded candidate is 3 insertions and 14 deletions across the arm64 generator header and the existing one-line source-manifest path correction for shared libbpf headers. It changes neither P nor the trusted loader nor the checker. Design conformance: kprog/docs/design.md says to specialize a faithful interpreter into eBPF and let the stock verifier perform its ordinary safety analysis. Internal linkage removes unused generated code; C pointer formation exposes the existing offset to ordinary compilation.

Raw output: `/workspaces/kprog-raw/aotelreg/candidate-aotelreg4/`. It contains `applied.patch`, `identity.json`, `layout.json`, `requests.tsv`, `gen/`, the returned verifier JSON and compressed log, and the guest completion records. Three preparatory generation attempts stopped at omitted sparse-worktree dependencies and remain in `gen-attempt1/` through `gen-attempt3/`. One successful B generation and one load completed. The task worktree is dropped with its patch retained.

Next: create a fresh task worktree on current master; start from `candidate-aotelreg4/applied.patch` and preserve intervening generator changes. Check newly generated B for all six OTel requests, including post-BxGDlf, and the two Tracee requests from atrlimit7. If a source-identical candidate can be retained, do not reload its retained B. Tracee's saved comparison candidate remains under `/workspaces/kprog-raw/atrlimit/continuation7/`; its two request rows and existing source patch are the starting evidence. Land only after the required request comparisons gain with no accepted request lost. This step ends at one candidate generated and loaded.
