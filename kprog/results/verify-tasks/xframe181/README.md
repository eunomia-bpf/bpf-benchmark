xframe181 continuation, 2026-12-07T08:04:13.395092+00:00.

The inherited generation at 97401c66548770d882d5e0089321008e0386a22d
ended with MemoryError after 3838.1 s in low_byte_discriminator_loads.
It produced no B, comparison, claim, or checker load. The generation log
and source identity remain under /workspaces/kprog-raw/xframe179/gen/.
Previous verdicts remain B336894 / P 0x3e7 / 416 processed at 40253dc308,
and B61083 / P 0x2d8 / 74,539 processed from the earlier retained B.

Unlanded production commits in the xframe181 task worktree:
d85a0b9e57 Preserve zero-extended ALU32 values in private spill webs.
4fac9fcf36 Release completed scalar layout analysis tables before demand propagation.
The first restores candidate 97401c6654 on the current baseline. The second
releases completed lane-state and numeric-dependency tables and reuses
parsed MIR in the discriminator query; all layout rules remain identical.
Design sentence: 受保护的 service 把忠实解释器 I 特化到 P.
Checks: 60 initial and 90 expanded exact layout/report and discriminator
comparisons against the previous implementation; expanded cases include
30 full scalar components. Three packing cases, three unknown-source
cases, 50 concrete value cases, and three compiler module parses passed.

Counts before -> after (supplied snapshot; no new verdict or census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Pipeline PID 1317655 started 2026-12-07T08:02:36Z. Only post-0s9h2j is
generated, CPUs 16-19, with a generation-only 6 GiB limit. Guest loads
run outside that limit. Expected generation finish about 09:10Z and first
verdict about 09:15Z. Outputs: /workspaces/kprog-raw/xframe181/generation.exit,
load.exit, load.json, bsame.log, claim.log, verdict-summary.log.
Worktree /var/tmp/kprog-worktrees/kprog-xframe181 expires 2026-12-07T11:00:26.612364+00:00.
The inherited xframe179 worktree was saved and dropped at 08:02:36Z.

Exact next step: after PID 1317655 exits, read generation.exit and any
load.exit/load.json once. The driver compares against retained xframe178 B
with bsame.py; same stops. For different B, vindex claim 0 retained or
3 busy stops; 1 reserved permits one load and add. Use vlog.py for a verdict.
On named gain land xframe181 with wt.sh land, then remove consumed scratch.
On refusal map the first instruction and processed count next to the prior
records, save/drop, and change the measured value. On generation error,
finish only that missing step. Land or save/drop before the worktree TTL.
Blocker: the missing generation and first-verdict pipeline is running.
