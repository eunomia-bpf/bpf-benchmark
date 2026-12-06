xtetlimit124: scalar CMOV32 and aligned immutable-frame read candidates.

Counts: Tetragon 0/14 -> 0/14 retained landed acceptances. Other applications unchanged. No checker claim or load has run in this task.

Production commits in the active task worktree, not landed:
e6fc2aea5c Record aligned frame read equivalence evidence
27fe726b0a Read aligned immutable frame restores at their proved native width
205edbaa53 Specialize scalar register CMOV32 without tag temporaries
ebfd060515 Publish Boolean lanes with a clear and insert expression
c24e1ecf97 Read proved allocated frame bytes without a released-frame temporary
6892b4ae1d Reuse the existing byte-read binding in fixed-frame restores
8e02d67e99 Publish packed Boolean bits with unsigned subtraction
c18bc2ca66 Read immutable frame bytes only on the scalar restore branch
5dfcc3eb9d Specialize live fixed-frame restores and Boolean publication together

At 205edbaa53, post-13aOPX has 66,624 instruction slots and a 520-byte frame; bsame reports different from retained 6db4b194e6 (66,618 slots, 520 bytes). Its frame precheck prevents a load. The 44 references at -520 include B29702/P0x165e, B29782/P0x1685 and B33086/B33118/B33127/P0x216d. Retained instruction windows show the first temporary holds the scalar CMOV32 result until the later full-word store; the same slot holds local load temporaries at P0x216d. Exact references and instructions are retained in the JSON evidence. These are frame measurements, not ordinary checker verdicts.

Recognition tests pass for 30 frame restores, including overlap-write rejection and changed-RSP rejection. CMOV32 recognition selects five sites, including P0x1658, and rejects a non-scalar operand or missing source contexts. The ordinary handler and scalar CMOV32 lowering agree in 98 boundary-value cases. The actual owned-read macro and direct aligned 64-bit read agree in 33,280 allocated cases. Native condition evaluation, flags and false-branch 32-bit zero extension are retained. Direct reads retain the materialized address and saved-cell tag branch.

The second candidate 27fe726b0a fixes the owned read's statically proved aligned 64-bit width. Generation for post-13aOPX and post-1O5BCt runs sequentially in PID 179025, started at 2026-12-06T18:27:07Z, expected to finish about four minutes after that start. Source at e6fc2aea5c differs only by the evidence row from 27fe726b0a. Outputs: /workspaces/kprog-raw/xtetlimit124/gen, generation.log, generation.exit, frames.json; scratch /var/tmp/kprog-tmp/xtetlimit124. Worktree /var/tmp/kprog-worktrees/kprog-xtetlimit124 remains active (created around 18:22Z; remove or land before 21:22Z).

Exact next step: read generation.exit and frames.json. Compare post-13aOPX with attempt-205edbaa53/gen using bsame.py; compare post-1O5BCt with xtetlimit122/gen. A frame over 512 bytes stops before a claim/load; map its deepest references with frame_refs.py and map_frame_clear.py (adjust hardcoded candidate label), record the measured cause, save and drop the worktree. For each changed B at most 512 bytes, run load_once.py REQUEST once; it compares B, claims with vindex and stops at retained or busy. The loader's generation-only memory bound is outside guest loads. On an ordinary refusal retain its indexed verdict and use the documented xlsframe13 diagnostic runner once to record visits at P0x1d30/P0x2104/P0x1cfa against 978960/524606/522688. On named gain cover the other twelve still without retained acceptance and land with wt.sh land. Record the launcher/source commits used by the loads.

Snapshot 2026-12-06T18:28:19.426399+00:00. No timing, image or kernel build ran. Blocking condition so far: first candidate frame remains 520 bytes; the aligned-width candidate has no completed frame measurement yet. The session ends while generation runs, per the no-wait rule.
