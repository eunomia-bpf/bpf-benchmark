# Physical skb candidate closure and remaining audit

The four-request candidate generation/comparison/first-load step is closed.
The complete 62-request audit remains incomplete. Production commits: none.
No B was generated or loaded in this continuation. The inherited pside9
attempts include four generation errors, four completed B and four first
loads. Each candidate/context still has exactly one indexed load. All four
native proof objects are byte-identical to the retained physical-entry P.

post-Kz5ys3 and post-v5OkZx: candidate refused at B67, processed65,
stack128. post-Xpuai5 and post-l4q9XW: candidate refused at B106,
processed96, stack136. All read bytes168..175 and then fail the socket
argument type requirement of bpf_sk_fullsock. Retained physical-entry B
at19a5fb6e36 and candidate B at546f11a260 plus the saved patch keep their
separate refusals. Historical public-context B keep their acceptance.

The tested same-byte form gains no acceptance; the worktree is dropped.
Saved delta: /workspaces/kprog-raw/worktrees-saved/kprog-pside-20261204T054245Z/.
The receipt also preserves pside9-candidate.patch, whose SHA-256 is
390951c8cc3df5a50b86249c2649536ce3cdf16280ea5f6914a95563591c9241.
The verification-tool source is508fd438b146880fc4b7de0b44b8087745cb7257.

The next step is the admitted physical skb guard proof. Start with
pside11-analysis.md, pside11-entry-source-evidence.txt,
pside8-layouts.json, pside8-instruction-evidence.txt and raw
/workspaces/kprog-raw/pside/pside7-entry-runtime.txt. Trace the offset88
union lifetime across all cgroup ingress/egress entry paths, including
skmsg direct-ingress and backlog transitions and preceding attached
programs. The inspected test-run path leaves it zero; that fact alone
does not supply a full attachment-domain invariant. If the guard is
reachable, record the admitted input and full path to the socket argument;
if excluded, establish the complete invariant and its ordinary-checker
representation. Preserve bytes168..175 and the helper's existing contract.
Do not load the saved candidate again: it already has its one verdict.

Then continue the other55 pending requests from pside11-inventory.tsv,
its instruction evidence and the per-request next_step. Start from current
master through wt.sh for any next compiler change. The three accepted
Cilium requests keep their retained verdicts. No full unsafe-P class was
added without an admitted native input/path. Current blockers are the
complete physical-entry guard invariant and the remaining native
input/path or compiler representation proofs in that inventory.

Retained physical-entry cohort counts, before -> after: x86 Tetragon0/17
->0/17, Tracee0/15 ->0/15, Cilium3/8 ->3/8, OTel0/1 ->0/1; arm64
Tetragon0/15 ->0/15, Tracee0/6 ->0/6. Total3/62 ->3/62. These are task
cohort counts, not a new master census.

No background generation, load or guest process remains from this task.
Expected finish times: none. New continuation records are in
/workspaces/kprog-raw/pside10/; candidate records remain under
/workspaces/kprog-raw/pside/.
