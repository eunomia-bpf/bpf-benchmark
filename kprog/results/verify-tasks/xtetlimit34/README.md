# x86 disjoint spill lifetime reuse

Production: no landed change. Candidate 28fc145d6226279718f1137a1c5d58e729726a68 Reuse disjoint x86 spill lifetimes after frame packing (3 production lines, 1 evidence row).
Prerequisites: e75b15bbb5 f070ad8c1c c2cc2c0df3 254b26b3ff 04c8cae319 def8620dbb 6bcf3d2bbc.
Tetragon named cohort: 0/14 -> 0/14 accepted; 14/14 remain refused. Other applications outside scope.
Completed: reuse private scalar spill 215 in dead cell 201; frame 520 -> 512 B, helper frame 0 B. Five lifetime boundary cases pass. Independent forward last-writer dataflow across 20094 blocks and 77 accesses finds zero conflicts. Production MIR equals measured candidate.
Generation at 28fc145d62 succeeded in 78.1 s under its 6 GB generation-only limit. bsame against xtetlimit33/iter/gen: different. Claim exit 1 reserved; one guest load outside that limit; add indexed refusal and released claim. Load and guest exit 0.
B at 28fc145d62 refused at B43028 after 16777217 processed instructions (processing limit), with 512 B measured stack. B43027 maps to P0x25b7; B43028's BTF source is in an inline header. B at 827d340a22 keeps its earlier B27326/P0x167b/-520 refusal.
Raw outputs: /workspaces/kprog-raw/xtetlimit34/reuse/. Verification source identity is in verification-tool.json.
Saved candidate and prerequisites: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit34-20261205T224713Z. Worktree removed. No background jobs remain. Compiler scratch removed.
Exact next step: restore 28fc145d62 and prerequisites in a fresh authorized worktree; run the permitted processing-limit state capture once for this indexed B using the x86 xlsframe13 runner, with capture explicitly diagnostic beside its indexed refusal; histogram B43028 and its controlling joins near P0x25b7, then lower the measured state expansion with source semantics intact. Generate and bsame-compare a changed B before its first claim/load. Land on a named gain.
Blocker: processing limit at B43028 after 16777217 instructions; no named acceptance gain to land.
