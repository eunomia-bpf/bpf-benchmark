# Bounded copy loop lowering
Landed 590469645a: Simplify generated arm64 control flow before scalar promotion (14 production insertions, 7 deletions). B was generated at 8edc23b6d2; the production file is identical after rebase. The verification-tool commit and guest identity are in source-identity.json and guest-identity.txt.

Collected 24/24 generations, all successful and all at the same source commit from start to finish. Every B was compared with bsame.py. The shared verdict index authorized 22 first loads on Spark1; post-zL9Ezm and post-pzCbRM reused their equivalent B/context verdicts after the corresponding claimed loads completed. All 24 verdicts are indexed.

New arm64 Tracee acceptances: post-FALQqL (328712 processed, stack 368), post-QxXP3m (282154, 328), post-TbY8k0 (437301, 336).
Original cohort: x86 Tracee 7/8 -> 7/8; x86 Tetragon 0/2 -> 0/2; arm64 Tracee 9/28 -> 12/28; arm64 Tetragon 0/2 -> 0/2; total 16/40 -> 19/40.
Extended cohort including the three frontend requests: arm64 Tracee 9/31 -> 12/31; total 16/43 -> 19/43.

Remaining candidate refusals: 20 processing-limit verdicts at 16777217 instructions; post-HH7346 reports R3 !read_ok at B376 (1006119 processed, stack 376). programs.tsv and refusal-evidence.json record each instruction and original log. post-PdgJV5 has the processing-limit diagnostic inline at B26128; the receipt extracts that diagnostic directly.

Next step: continue refused arm64 processing-limit requests from landed master. Start with refusal-evidence.json, programs.tsv, /workspaces/kprog-raw/copyhelper18/remaining19-arm64/, and kprog/verifier_shaping.py:arm64_counted_region_plan. post-BGQq50 and post-H1lcV9 have 64-bit x9 counting loops bounded at 0xfff. Merely extending the 32-bit recognizer to 64 bits found zero eligible regions: their sole entry targets the comparison rather than the body header. The entry predicate at line 3843 refuses these shapes (native sites BGQq50 0xdc4/0xf40/0x2c80; H1lcV9 0x111c/0x124c). A continuation must preserve the initial comparison, native flags, body order and counter values when structuring these loops. entry-analysis.log and native-loop-shapes.log record the evidence.

The 4-insertion/3-deletion width-recognition exploration was saved without landing in /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper20-20261204T124511Z/uncommitted.patch; its worktree was dropped. It generated no B and performed no loads. Raw analysis entry points: inspect20-master.py, shape20.py, trace20.py (the latter used the dropped exploration worktree). Do not regenerate any retained acceptance. post-HH7346 retains its separate R3 initialization refusal.
No generation or load process remains. The prior copyhelper19 worktree was landed and removed. No infrastructure blocker is observed.
