xframe158 result

B at 62a26f3d4a874e4c2c62f944a4cfbae83f0dff6d, request post-0s9h2j,
was refused at the processing limit: 16,777,217 processed, B328589,
472+0 frame bytes, rounded chain 480 bytes, 335,639 instruction slots.
Read xframe157's completed first verdict and index-add receipt. No claim,
regeneration or ordinary load was repeated in this session. Verification
source is 42fcceacadeccb063f960d8a1beeaca6b036c403.

One permitted state diagnostic completed for that B. Full counters cover
16,777,217 visits with zero read failures or out-of-range instruction
indices. POP restoration accounts for 8,874,043 visits, 52.893%, compared
with 46.298% at 58d780902183. The largest POP source group is P line 5811,
1,862,185 visits. Other P lowering: 23.276%; frame retirement: 2.377%.
The diagnostic leaves the indexed refusal attached to its original B.

Recorded POP instruction annotations, incoming instruction edges, saved-tag
masks and loaded value shapes for all nine observed BTF POP source groups
(567,091 instruction annotations). There are 203 static POP source groups;
the retained circular state buffer covers a portion of the full traversal.
R12: B328548 saved tag 9 on 5,842 observations, B328554 saved scalar
interval 0..4294967295 on 5,842 observations, B328556 destination tag 0
on 5,842 observations. R13: B328582 saved tag 9 on 5,842 observations;
B328597 saved scalar interval 0..1023 on 5,841 observations. The terminal
B328589 is the R13 tag AND before the final saved-value load.
R14/R15 saved tags are 6; the context restore tag is 1. No recorded
source-group/slot/value-shape combination has multiple observed saved
tags. Scalar identity numbers differ across paths; original annotation
examples and edges remain in pop-state-evidence.json. Equal interval
shapes do not establish equal native runtime values. Additional mask
observations, including R12 destination tag 0, are labeled separately.

Recovered the candidate chain in the task worktree and committed it as
894baf5b78, Recover saved-cell lowering for POP state comparison.
No additional production normalization is justified by these observations.
No named request gained, so no production change landed. Saved and dropped
xframe157 and xframe158; both worktrees are removed. Raw objects, first
verdict logs, diagnostic counters and compressed state logs remain.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Exact next step: recover 894baf5b78 in the next task worktree and trace
incoming live scalar/stack identities and bounds before the R12/R13 POP
entry (B328545/B328580), using this retained diagnostic. Locate the first
branch that preserves distinct native value relationships, before choosing
a faithful state representation change. For any changed B, compare with
the retained object and obtain its first indexed verdict only once.
No background jobs remain. No infrastructure blocker is recorded.
