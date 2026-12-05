# Arm64 Tracee tag-transfer continuation

Tracee post-TNNfTY: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Application totals remain with the coordinator census.

Restored the nine aframe77 commits at base 69ff86ba99. Production candidates remain unlanded:
- dd94b8e2b7: numeric destination-word iteration.
- 2fdfb1d545: explicitly bind the numeric iterator counter. Macro comparison: 532,480 matching tag/payload/pointer states. Generated B differs from aframe77/gen-half. One claimed/indexed arm64 guest load refused B25459 (R3 scalar store base) after 78,595 processed instructions. Object frames main/helper 464/32 B; guest reports 432+0 B at the refusing path. Its retained verdict remains attached to this B.
- f306fab290: clear noncopy writes using constant packed-tag slots, retaining untouched tag SSA facts. Full-transfer comparison: 532,480 matching states. Generation status at 2026-12-05T12:45:44.884441+00:00: 0.

The numeric-iterator B passed the earlier processing-limit location and reached a typed-memory store whose address representative is scalar. instruction-evidence.json records the measured location and packed-tag range. No semantic acceptance is claimed. The second candidate separates scalar/nonstack-source clearing from stack-tag copying; the checker is unchanged.

Raw evidence: /workspaces/kprog-raw/aframe78/. Numeric B: gen-num2/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o; verdict: verdicts-num2/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.log.gz; index claim/add: num2-claim.json, num2-index-add.json. Verification source is base 69ff86ba99. The load ran on spark1 in /home/yunwei37/kprog-verify/aframe78-num and its guest finished. No accepted request was generated or loaded.

Next step: retain /var/tmp/kprog-worktrees/kprog-aframe78 at f306fab290 while generation finishes. Generation wrapper PID 853763, script /workspaces/kprog-raw/aframe78/generate-clear.sh, outputs gen-clear/, generation-clear.rc and generate-clear.log; expected finish by 2026-12-05T12:50:44.884441+00:00 (estimate). There is no generation-process memory limit on guest loads.

Once generation-clear.rc is 0, compare gen-clear/.../trusted_arm64.bpf.o with gen-num2/.../trusted_arm64.bpf.o using coordinator/tools/bsame.py. A distinct B gets vindex.py claim with /workspaces/kprog-raw/aframe78/context.json and one arm64 load, then vindex.py add. package.py clear 009 creates the retained guest layout for a fresh Spark output directory. Land aframe78 only if post-TNNfTY is accepted; otherwise retain its measured refusal, drop the worktree after generation ends, and preserve the patch chain. If the B reaches the processing limit, run the allowed rotating capture once for that B. The old numeric B must not be loaded again.

All twelve candidate-chain patches are already durable in /workspaces/kprog-raw/aframe78/saved-chain/. Worktree was created at about 12:28 UTC and must be landed or dropped before its three-hour TTL. Start from ARM64_SIM_L_MEMORY_TAG_TRANSFER / ARM64_SIM_L_MEMORY_TAG_CLEAR in kprog/arm64/arm64_sim_local_bpf.h, the constant-slot clear override in kprog/verifier_range_shaping.h, and instruction-evidence.json.

Blocker: numeric iteration exposes a later typed-address refusal; constant-slot candidate has no checker verdict yet. No diagnostic capture is required for the numeric B because it did not reach the processing limit. No transfer server or guest remains running. The generation process is retained; this session ends at the no-wait boundary.
