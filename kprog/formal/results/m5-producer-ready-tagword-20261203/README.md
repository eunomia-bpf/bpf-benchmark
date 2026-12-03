# Producer entry readiness shared tag-word migration

Proof commit: cfaa435c1ef99927b3e450d85256f166db01f552.

One proof module, +36/-24; runtime production +0/-0. EntryReady uses nineteen source locals, base row 9, return row 18 and seven ghost locals. The zero shared-word input of ContextSetup is derived from StackBasePrefix.tagWord and StackBaseProvider.shared_word. Original local separation and the combined setup/provider frame preserve this observation to the first PUSH. Result exposes shared_word. The kind6 and kind1 full-entry premises and all original readbacks, frames, access and frontier conclusions remain. No axiom is added.

The source build and two fresh public theorem axiom queries pass. No sorryAx, Lean.ofReduceBool or new axiom. CPUs 16-19, two threads, 8 GiB guard; no cutoff.

| Module | Seconds | Peak PSS KiB |
| --- | ---: | ---: |
| X86ProducerEntryReady | 4.97 | 1,927,223 |
| closure | 1.85 | 1,790,548 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.

EntryReady builds from current source and both fresh public theorem axiom queries use its new artifact. Imports use the retained formal51 overlay and its predecessors. The full dependency scan, including the earlier 353 blocked modules, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD stays at its imported boundary.

Compile the two direct EntryReady importers KProgFormal/ClightRefinement/X86ProducerPushCall.lean and X86ProducerSubCall.lean against /var/tmp/kprog-tmp/formal52/lean, then follow their downstream modules and resolve source failures before the full dependency scan and 1,317-query suite. These two source files still lack a noncomputable section. Start from this receipt run.py and compile.sh. The overlay links all retained formal51 artifacts; unlink only a target olean symlink before building its source. The original dependency scanner and query suite are coordinator/cx/formal16/topo-guarded.py and PublicQueries-final-source2.lean; adapt their import/output paths to the current overlay and keep raw logs on the PVC. Do not treat retained artifacts as a completed current-source scan.

No external blocker. This entry-readiness migration step is complete.
