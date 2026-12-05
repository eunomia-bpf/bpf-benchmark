# xlimit47: Tracee post-g3rXmG accepted and landed

Named Tracee cohort: before 0 accepted / 1 refused; after 1 accepted / 0 refused. These counts cover post-g3rXmG; application-wide totals belong to the coordinator census.

The completed xlimit45 candidate at c8719de5cb08507cac321ce29833dd8c5f6f0b08 was accepted by the stock checker. Its retained first-load log reports 6,915,302 processed instructions and frames 480 + 16 bytes (rounded call chain 512 bytes). Generation, guest load and verdict-index add returned 0. The executable-object comparison reported different from wordguard/gen before the single indexed load. This session reused that completed verdict and performed zero generation and zero loads.

The production series landed and pushed through wt.sh land xlimit45; its final commit is dc630de674. The worktree was removed. The series preserves stack-backed capacity provenance, places captures after their native entry labels, preserves request identity at the existing zero branch, and reuses its checked low word at the original copy-count LEA. Design: kprog/docs/design.md step 2 specializes a faithful interpreter and submits it to the stock checker. The existing source predicate and flags are preserved.

Landed commits:
- 66da5f3345324aaa7b38ecbdcc2ab58680ca0804 Preserve stack-backed capacity relations across component copies
- 2a35cfaeab855988a901229bd9226e625bbd8698 Execute capacity captures at their native entry labels
- 9e2fc9dcf55cbea2cb6d4054cc608ccb09bf2bf6 Preserve native copy request identity at its nonzero branch
- 4151ed392600d05890b1dbfdf19fc24ed446d3c7 Preserve copy-request bounds at the existing zero branch
- dc630de674d699cec1ed04c6ba620829d17ae96a Reuse the guarded request at the native copy-count LEA

The retained acceptance was generated at c8719de5cb; the landing rebased the candidate series onto current master. Concurrent freeze-open.tsv additions were retained alongside the existing task evidence rows. Both master and origin/master contain dc630de674. Retained refusal records for 20a8093af8 and 83510da8a9 remain in xlimit45's receipt and raw outputs. The prior 17 guard/LEA checks and dominance evidence are recorded in kprog/results/verify-tasks/xlimit45/result.md and /workspaces/kprog-raw/xlimit44/dominance.json.

Evidence: verdict.json, /workspaces/kprog-raw/xlimit45/captured/candidate-state.json and its compressed candidate-verdicts log. Integration logs: /workspaces/kprog-raw/xlimit47/{rebase.log,land.log}.
