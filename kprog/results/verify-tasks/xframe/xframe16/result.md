# Single-entry per-CPU auxiliary storage: completed pilots

The five-pilot step is complete. Four newly generated B objects differed from
their retained objects under bsame and each received exactly one stock-checker
load. All four were refused. The fifth request failed generation in llc-18.
There is no acceptance gain, so the candidate was saved and its worktree dropped.
Production commits: zero. Performance runs: zero. Background jobs: zero.

Generation source: 99c2e2efcbefc20248dc87b8a0ad4e619f5a29bc plus the
candidate in ../xframe15/candidate.patch (29 additions, 8 deletions).
All loads used verification revision 2bd897813666ac8b475ef08c9d874681cc8c03e8;
verification-identities.json records the host and guest-script identities.

| Application | Unique named | Before accepted / refused / generation errors | Retained after accepted / refused / generation errors |
|---|---:|---|---|
| Tetragon | 51 | 0 / 50 / 1 | 0 / 50 / 1 |
| Tracee | 9 | 0 / 9 / 0 | 0 / 9 / 0 |

The 14 xsleep requests are members of these 60 requests. The 55 non-pilots
retain their recorded results. There was no pilot gain to open fresh cohort
generation. programs.tsv records every request's before and after status.

| Pilot | Before first refusal: B / offset / processed | Candidate first refusal: B / offset / processed |
|---|---|---|
| post-EFJCpH | B1 / -744 / 2 | B3 / -528 / 4 |
| post-Gx6qG2 | B1 / -1216 / 2 | B7 / -520 / 8 |
| post-MtIuQx | B228 / -520 / 203 | B1 / -616 / 2 |
| post-cFmuAG | B1 / -544 / 2 | B1 / -632 / 2 |
| post-JnVyYp | generation error: 4096-byte BPF stack limit | generation error: 4096-byte BPF stack limit |

Each of the four refusals is an 8-byte invalid stack write. The one-line
verifier summaries were read first, then the surrounding register state and
instructions. vlog-summary.tsv and refusal-excerpts.txt retain both views.
post-JnVyYp reached llc-18 after frame packing; llc returned 1 and emitted
"BPF stack limit is exceeded" with -bpf-stack-size=4096. It produced no B and
received no checker load. generation-failure.json records the command and
first diagnostic. Its generation duration was 6482.2 seconds.

The loader accepted the single-entry internal ARRAY representation and reached
the stock checker for each generated pilot. The arena uses CONFIG_NR_CPUS=8192
from the guest kernel config and a CPU index masked by 8191. The loader has
no smaller value-size bound than the ARRAY allocation contract; the kernel's
value_size check permits values through INT_MAX. The source and config
evidence is in ../xframe15/loader-size-contract.txt. These constraints were
checked before the pilot loads.

Source inspection also identifies a representation constraint for the next
change: ordinary writable-map reads become unknown scalars, whereas fixed
stack spills retain register state (kernel/bpf/verifier.c:7714-7763 and
5530 onward, kernel revision 7647a62dea39f0515785a55c1afd64ba8b1456bf).
This is source evidence; the four actual pilot first refusals remain stack
writes. The checker and loader were unchanged.

Raw output: /workspaces/kprog-raw/xframe15/.
Saved candidate: /workspaces/kprog-raw/worktrees-saved/kprog-xframe-20261203T222734Z/.
The generation and load driver have both exited; finish-state.json records
their exit values and the worktree removal.

Next: reduce the remaining compiler spill frame for post-EFJCpH while
retaining typed representatives and scalar ranges. Start from
kprog/verifier_range_shaping.h, kprog/x86/x86_sim_local_bpf.h and
kprog/verifier_shaping.py:automatic/frame_allocation, using the saved candidate
patch and the retained post-EFJCpH B and refusal excerpt under the raw run.
Regenerate changed B, compare with bsame, and give each changed B its first
stock-checker load. Pilot acceptance gains open the remaining cohort step.
