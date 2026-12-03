# xcensus8 short-session checkpoint

Production changes: none. Receipt: kprog/results/verify-census-x86/20261203T0800Z/.
Fixed generation source: d57162001f697cb24a308bca37e10b4653a12d4a.
Verification utility: c6db3ef927932077af2c9cbe7b9507c483d222f9.
111/388 requests with P generated and loaded, 72 accepted, 39 refused, 277 pending. Three original requests have no P. Zero duplicate load attempts and zero inherited byte-identical objects. Each current object hash, loader application and log path has been audited.

0600Z -> completed current snapshot:
BCC 20/25 -> 24/25 (complete).
Cilium 33/64 -> 38/64 (complete).
Katran 1/1 -> 0/1 (complete).
OTel 6/14 -> 5/14 (complete).
Tetragon 19/116 plus one generation error -> 5/7, 110 pending.
Tracee 17/167 -> 0/0, 167 pending.
The retained source-specific ledger with these completed outcomes is 107/387; the current all-program census is incomplete.

The original BCC losses post-12BpXc and post-hrK7nx were introduced by 5703027559f9294c387e51a8d321792429d81815 and repaired by 9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3. Their new d57162001f B both pass with 6,863 processed instructions, stack 72. No previously accepted BCC program is lost.

New accepted-to-refused requests: post-nviD7W, post-VDKo39, post-dvpaJS, post-xJn0TD, post-zTl1tu. First-error summaries and 32 preceding checker lines are in new-regressions.md, loss-vlog-summary.tsv and loss-register-states.txt. Their introducing commits remain to be isolated; the later x86 source points are 4f5d3f461e, 0dfb182f74 and 2345b1174d. post-JnVyYp keeps its recorded llc-18 packed-MIR emission cause (configured 4096-byte stack limit exceeded) from the retained census; its new generation remains pending.

xcensus7 generation group 1449863 and loader group 1467336 were stopped on request; its 174 completed generations and 173 loads remain under /workspaces/kprog-raw/xcensus7 and xcensus7-partial/ in this receipt. Its worktree was saved and dropped.

Continue the existing jobs: generation group 1586110, loader group 1561812. Worktree /var/tmp/kprog-worktrees/kprog-xcensus8 was created at 07:46Z; resume before its three-hour expiry at about 10:46Z. It contains no production edits and must remain until generation completes. Generation started with six workers; 5,372 MiB resident memory exceeded the 4 GiB task allocation, so only that generation group was stopped and resumed with two workers, preserving all 111 completed gen.json files. Resident memory after recovery was 1,290 MiB. The loader is one 3 GiB/two-vCPU guest at a time with two workers on CPUs 8-9.

Exact next step: poll /workspaces/kprog-raw/xcensus8/{generation.log,loads.log,generation.rc,loads.complete} and the PIDs above. Run python3 /workspaces/kprog-raw/xcensus8/status.py and audit.py with stdin from /dev/null. Keep this fixed-source run; completed B must not be loaded again. Once it finishes, run prepare-receipt.py, inspect receipt/counts.tsv and transitions.tsv against both named references, isolate only new accepted-to-refused requests in a separate problem worktree, and commit the final census receipt with csub/commit.sh. Copy the existing stopped-run, memory-recovery and regression evidence into the final receipt as prepare-receipt.py recreates its standard reports. Drop xcensus8 with wt.sh after its jobs finish. No production commit needs landing.

No access blocker is present. The remaining work is completion of the 277 pending requests, post-JnVyYp's new generation, and historical isolation of the five newly observed regressions.
