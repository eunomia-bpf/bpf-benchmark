# Bounded copy loop lowering
Landed 590469645a: Simplify generated arm64 control flow before scalar promotion (14 production insertions, 7 deletions). B was generated at 8edc23b6d2; the production file is identical after rebase. The verification-tool commit and guest identity are in source-identity.json and guest-identity.txt.

Collected 24/24 generations, all successful and all at the same source commit from start to finish. Every B was compared with bsame.py. The shared verdict index authorized 22 first loads on Spark1; post-zL9Ezm and post-pzCbRM reused their equivalent B/context verdicts after the corresponding claimed loads completed. All 24 verdicts are indexed.

New arm64 Tracee acceptances: post-FALQqL (328712 processed, stack 368), post-QxXP3m (282154, 328), post-TbY8k0 (437301, 336).
Original cohort: x86 Tracee 7/8 -> 7/8; x86 Tetragon 0/2 -> 0/2; arm64 Tracee 9/28 -> 12/28; arm64 Tetragon 0/2 -> 0/2; total 16/40 -> 19/40.
Extended cohort including the three frontend requests: arm64 Tracee 9/31 -> 12/31; total 16/43 -> 19/43.

Remaining candidate refusals: 20 processing-limit verdicts at 16777217 instructions; post-HH7346 reports R3 !read_ok at B376 (1006119 processed, stack 376). programs.tsv and refusal-evidence.json record each instruction and original log. post-PdgJV5 has the processing-limit diagnostic inline at B26128; the receipt extracts that diagnostic directly.

Next step: continue the refused arm64 processing-limit requests with numeric iteration from landed master. Start with refusal-evidence.json, programs.tsv, /workspaces/kprog-raw/copyhelper18/remaining19-arm64/, and kprog/verifier_shaping.py:arm64_counted_region_plan. The saved read-only analysis inspect20.py reports zero recognized counted regions for post-BYpc61, post-BGQq50 and post-H1lcV9; loop20.py gives immediate-bound sites. Do not regenerate the three newly accepted requests or any earlier acceptance. Keep post-HH7346's register-initialization refusal recorded separately.

No generation or load process remains. The prior copyhelper19 worktree was landed and removed. No infrastructure blocker is observed.
