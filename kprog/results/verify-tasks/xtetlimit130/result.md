xtetlimit130 completed the named frame step; no landing.
Saved production commits:
d2521bbeff Restore measured fixed-frame scalar lowering candidate.
1a194e5e35 Recognize hexadecimal displacements in scalar address lowering.
9052ba85c5 Preserve scalar tags after register conditional word moves.
89d853c560 Reconstruct immutable global addresses at spill reloads.

Tetragon 0/14 -> 0/14 retained landed acceptances. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0 named requests.
Peak measured before generation: 64 -> 63 live cells, 504 -> 496 live bytes, by rematerializing spill 187 (@__x86_sim_stack_arena+280). Both representatives: 520 -> 512 B frames; 59,384 -> 59,385 instruction slots; both differ under bsame. Fifteen focused cases passed.
post-13aOPX: one reserved claim and one actual load, refused at processing limit, processed 16,777,217, first refusal B27454/P0x20fd, stack 512.
post-1O5BCt: retained same indexed B/context refusal; zero second load. One durable add. Verify guest source commit 42fcceacadeccb063f960d8a1beeaca6b036c403; launcher commit 89d853c560.
No named acceptance gain; other twelve requests were not generated.
Saved worktree chain: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit130-20261206T214556Z. Worktree removed. No jobs remain.
Exact next: restore these four saved commits in a fresh task worktree. Run the permitted once-per-B full-state capture with /workspaces/kprog-raw/xlsframe13/diagnostic/run.sh against /workspaces/kprog-raw/xtetlimit130/candidate-gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o; histogram state visits at B27454/P0x20fd and use measured interval/type facts for the next semantics-preserving lowering change. Keep indexed normal verdict; do not repeat its normal load.
Blocker: stock checker instruction-processing limit.
