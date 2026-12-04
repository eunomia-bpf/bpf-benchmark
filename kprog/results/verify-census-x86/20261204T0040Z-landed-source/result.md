# Recorded landed-source audit

Receipt: kprog/results/verify-census-x86/20261204T0040Z-landed-source/.

The 385 requests are each classified once. Historical mixed accepted 252 -> retained landed-source ledger 234; 16 observed master regressions, two candidate-only acceptances, 133 with no retained acceptance. Per application accepted before -> landed ledger: BCC 25 -> 25; Cilium 59 -> 59; Katran 1 -> 1; OTel 12 -> 12; Tetragon 64 -> 50; Tracee 91 -> 87.

Current-source coverage is a separate result: 17 accepted B at census source 3d0cdaec50ec9182a33c1f37ab4559f3e213627f; 217 historical landed acceptances lack current-source B equality or accepted-verdict evidence. Fifteen of the 16 observed regressions have only a predecessor-source refused B; post-q5UtGl has its refusal at the census source. The receipt reports these gaps explicitly instead of calling 234 a current-source acceptance count. The requested definitive current-master census cannot be completed from these records with generation and loads forbidden.

Exact next step: assign one declared-master census refresh starting from current-source-gaps.tsv, requests.tsv, input-verdicts.tsv and their named retained gen.json/B/log paths. Compare newly generated B with retained B via bsame.py; keep identical verdicts; use vindex claim/add for first loads of changed B only. The 16 observed regressions and their two source commits are in regressions.tsv; the two unlanded cases are in candidate-only.tsv. No source fix is part of this records task.

COMMON.md was backed up and gained the requested one-line census rule. This task generated zero B and loaded zero B. There are no task background jobs, PIDs, or expected finish times.
