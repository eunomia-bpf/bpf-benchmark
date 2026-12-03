# PUSH temporary and operand provider migration

Proof commit: 61fac2b9a2d3713b514aecfc28265ce321e9ecda. Baseline: 9db3ed161906dcca71fcfae4e3cdceb6abd889d2.

The current-source checks exposed noncomputable dependencies in the generated export. X86ProducerPushTemporaries.cached now has a noncomputable declaration, and X86ProducerPushOperand uses a noncomputable section. The proof-source diff is +3/-1 lines in two modules. Theorem statements and proof bodies are identical across the proof commit. Runtime production code is unchanged.

Both providers compile from current source. PushTemporaries moves from a failed source build to a successful source build; PushOperand likewise moves from its retained failed source build to a successful source build. The initial batch stopped at PushTemporaries, and the fixed batch reached PushOperand. All attempts retain their own logs and command/source-hash receipts.

The eight public theorem type/axiom query pairs pass. Their closures contain neither sorryAx nor Lean.ofReduceBool. The existing CC.externalFunctionsSem and CC.inlineAssemblySem imported boundaries remain visible in the relevant closure output.

CPU affinity is 16-19, each Lean invocation uses -j2, and the retained summed-PSS guard records no memory cutoff.

| Invocation | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
| X86ProducerPushOperand-fixed | 1 | 3.95 | 2045783 |
| X86ProducerPushOperand-migrated | 0 | 3.94 | 2046281 |
| X86ProducerPushTemporaries-current | 1 | 31.18 | 3679943 |
| X86ProducerPushTemporaries-fixed | 0 | 31.40 | 3680126 |
| public-closure | 0 | 1.24 | 1795785 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

counts.json records application-named ClightRefinement source-module and theorem/lemma inventories, including private/protected declarations. The application source blob lists are identical across the baseline and proof commits. These are source inventories, independent of dependency-build coverage. No full-scan or application verification-count change is established by this step. No stock-verifier load or timing run was performed; kprog/verify is unchanged.

## Next step

Rebuild X86ProducerPushReadValue from current source, followed by X86ProducerPushRead, X86ProducerPushReadReturn and the subsequent PUSH providers in provider-order.json. Use the fresh PushTemporaries and PushOperand artifacts under /var/tmp/kprog-tmp/formal58/lean. This overlay contains per-file links to the preceding dependency set; remove the individual output link before compiling a provider into its own local artifact. Artifact presence establishes no current-source compatibility result.

Start from this directory: compile.sh, operand.sh, run.py, PublicQueries.lean, provider-order.json and source.patch. The current production sources are kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushReadValue.lean and the following provider files. Keep the same 8 GiB guard and CPU affinity. Raw evidence is retained on the PVC in this directory.

After the provider chain compiles, migrate HeaderReady/SubResources to the current 19-entry header and shared tag-word contract, then SubAllocated/SubReadSite, the full dependency scan and the 1,317-query suite. The earlier 353 blocked modules remain open. Formal16 topo-guarded.py and PublicQueries-final-source2.lean remain the full-scan starting points. Pointer-valued unsigned-long ADD remains at its imported boundary.

This session completes the two-provider migration step. No external blocker. The remaining internal boundary is the rest of the current-source PUSH provider chain and the HeaderReady/SubResources contracts.
