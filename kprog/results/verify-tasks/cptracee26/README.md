# Tracee candidate verdict and native instruction mapping

Tracee `post-3EJcuD`: named-request acceptance before 0/1, after 0/1. No whole-application census was run.

The predecessor finished before the reboot: its pipeline ended at 2026-12-05T22:10:23Z. B generated from `579e48c3a1`, ending at `690735d7f1`, differs from the retained `dd10f34f...` B. Its single stock-checker load was indexed as refused at B64313 after 3,482,258 processed instructions, stack 472+16 bytes. The generation source identity stayed the same while the final test commit was recorded. The verifier source was `690735d7f1`.

This continuation restored all six commits in its task worktree, compared the existing B with bsame.py, and received claim exit 0, retained refusal, under key `d319ad65d19811794f1ec4b756ffef14e71e789929f416a39e0659b155418529`. It generated zero new B and performed zero loads. The earlier B at `13a7e84ca3` keeps its B59943 refusal; the candidate keeps its separate B64313 refusal.

B64313 is the one-byte load corresponding to native P0x2510, `MOVZX ESI, BYTE PTR [RDX+RCX]`, in the loop beginning at P0x2501. Retained BTF source line 10995 matches the source-only reconstruction from the retained native proof object and restored candidate source. B64310 bounds the numeric iterator index to [0,4094]. At B64312 the checker sees `proc_info_map` (368-byte value), fixed base offset 280, plus that index. B64313 therefore reaches maximum offset 4374 and is refused. The measured cause is the copy-load address interval exceeding the map value extent. The checker remains unchanged.

Restored commits, saved and dropped without landing: `764fe86cb9` from `3fbcb006f2` (count-preserving lowering); `ea0ef7d96f` from `237ea9f58e` (numeric map-copy iteration); `7060576357` from `27f8d408d8` (remaining-copy iteration); `d3e9a6c5ee` from `4ddb58e4cb` (mixed-width spill preservation); `9e38e8ecc0` from `579e48c3a1` (scratch-liveness fixture); `8b8512d9ff` from `690735d7f1` (join/backedge fixtures). Original validation remains 337 differential cases and 10 eligibility cases passed. No tests were repeated.

Candidate patches: `/workspaces/kprog-raw/worktrees-saved/kprog-cptracee26-20261205T222723Z`. Retained B and checker log: `/workspaces/kprog-raw/cptracee25/`. This continuation's comparison, claim, source reconstruction and worktree records: `/workspaces/kprog-raw/cptracee26/`. Instruction details are in `instruction-evidence.json`.

Next: continue from the saved six-commit candidate; trace native RDX's field provenance and the copy loop's source extent at P0x2510, then preserve any source-proven interval during lowering. If the source permits the out-of-range access, keep the semantic refusal. Compare any newly generated changed B with this candidate and obtain only its first indexed verdict. There are no running jobs or remaining task worktrees. No landing occurred because the named request remained refused.
