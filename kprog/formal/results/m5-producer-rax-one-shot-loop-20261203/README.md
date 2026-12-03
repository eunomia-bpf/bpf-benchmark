# Producer RAX one-shot tag loop

Proof commit: 9547e5f8ade18741bc551b10987cb84c3d88fa1b.

Proof review: two library modules, +38/-13; production +0/-0. The permission-derived single assignment now accepts any continuation and retains every store/readback/frame property. The existing two-step write theorem is derived with the original type. RAX return uses the actual array-tag source loop: sequence entry, loop entry, assignment, skip to break, break exit and sequence exit. Four return/cast steps, two value-store steps and six tag-loop steps total twelve. No premise or axiom is added.

store-v2: pass; 4.88 seconds; peak PSS 1,838,830 KiB. CPUs 16-19, two threads, 8 GiB guard; no cutoff.
rax: pass; 3.77 seconds; peak PSS 1,796,078 KiB. CPUs 16-19, two threads, 8 GiB guard; no cutoff.
42 public axiom queries pass without sorryAx or Lean.ofReduceBool; no new axiom.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.

This focused check rebuilds X86ProducerGprStore and X86ProducerRaxReturn. Four axiom queries cover their freshly built theorems; thirty-eight use retained dependency artifacts. This step does not establish downstream source compilation. RaxPrefix and GprPrefix migration, the full dependency scan including the 353 previously blocked modules, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD stays at its imported boundary.

Start from KProgFormal/ClightRefinement/X86ProducerRaxPrefix.lean, then X86ProducerGprPrefix.lean. Review /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal42/pending-rax-consumers.patch as an unvalidated draft. Consume the added tagWord tuple member, compose the prefix Star directly instead of prefixRun.sound, migrate Fin 12 ghosts to Fin 7 and Fin 24 source rows to Fin 19, and thread/preserve shared-word row-eight reads through Outcome.frame and actual store frames. The twelve-step RaxReturn proof is now compiled. Use this receipt run.py with /var/tmp/kprog-tmp/formal45/lean and its retained formal43 overlay; rebuild downstream source modules before the full scan and query suite.

No external blocker. The next dependency is the RAX/GPR prefix interface migration.
