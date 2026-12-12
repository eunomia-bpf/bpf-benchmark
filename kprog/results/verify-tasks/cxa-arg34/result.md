# AArch64 argument-frame continuation

2026-12-12. Retained acceptance is 277/326 verifiable requests, 277/349 total. The 24 blank entry rows include one previously accepted request, post-m1Ugyx; aframe174/gen2 identifies its entry as tail_handle_snat_fwd_ipv4. The other 23 remain outside the verifiable inventory. index-counts.json records this association.

The existing packed-frame candidate 2568f12425 measured 464-byte entry frames, 480-byte rounded call chains, for post-7Jk1zZ and post-JJoagQ. Both B versions were refused at map-value ADDs with an unbounded scalar operand. Their logs remain under /workspaces/kprog-raw/cxa-tagpack24/verdicts-tag32/.

Committed a1068f405f and 120446f1da in the cxa-arg34 worktree: retain the raw bits of both ADD operands when the native analysis proves both non-stack, while preserving pointer-first dispatch. The change follows kprog/docs/design.md and adds no runtime refusal. e3fedc720b tests the production register-read macro and generated scope; 109 tests pass. 7aadf7ba17 records removal of 637294 bytes of completed test products. Active generation and MIR caches remain in use.

Generation PID 150974 uses ARCH=arm64, the retained ARM64 KERNEL_BTF, and one worker. It is temporarily paused by the corrected higher-priority filter build, whose driver resumes it in finally. Verification continuation PID 151842 measures the combined frames, generates the explicitly requested accepted BCC control post-80LhYn, and runs first loads serially after the first-family continuation and other ARM64 guests. It performs vindex claim/add and keeps every observation. Raw outputs: /workspaces/kprog-raw/cxa-arg34/. The two native/metadata twin groups cover 14+2 requests.

The retained kernel identifies as 7.0.0-rc2+. Linux 6.19.6 verification is unperformed. The verifier loader, native inputs, paper and benchmark settings are unchanged.

Next: consume loads-complete.json or verification.json, land actual gains with wt.sh land cxa-arg34, then run python3 -I /workspaces/kprog-raw/cxa-arg34/harvest.py /workspaces/kprog-raw/cxa-arg34 cxa-arg34. The worktree began at 2026-12-11T23:58Z and must be removed before 02:58Z. Preserve active compiler scratch until its captures are complete; clean it after use.
