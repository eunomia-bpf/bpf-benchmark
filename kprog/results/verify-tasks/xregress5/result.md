Completed: production 9057e1740d14d15df012888118275ae873436788, landed and pushed to master with wt.sh land xregress5.
Original candidate fc31a604cf26d4e1335420136170b84e1d8d72f5 was saved at /workspaces/kprog-raw/worktrees-saved/kprog-xregress5-20261204T042718Z after its three-hour TTL. Its identical production diff was reapplied in the task worktree and revalidated on current source.

Named application counts: Tetragon 0/14 -> 14/14 accepted; BCC 1/1 -> 1/1; Katran 1/1 -> 1/1. Cilium, OTel and Tracee have zero selected requests; their totals belong to the coordinator census.
Culprit: afcf5a63171e508fc0c4d001bb5fe969e821d492. Good source 29ac320f1b equals its immediate parent for the generation paths. Its 2576-byte B frame receives the indexed B9 stack-write refusal after 10 processed instructions. The repaired Tetragon B uses 360 bytes and is accepted.

Final source 82cbef8fe7c885ddf6061c3380cc2395933a0389: sixteen accepted requests; 16/16 B compare same with accepted candidate B. Final validation physical loads: 0. Original changed candidate B had one load per B/context using verification utility 508fd438b146880fc4b7de0b44b8087745cb7257.
Next exact step: coordinator master census; start from final-retained-comparisons.json, final-decisions.json, bisect-adjacent.json, adjacent-parent-inputs.json and results.tsv in this receipt. The census supplies application-wide counts.
Blockers: none. Background generation and loads: none. Task worktree removed after landing.
