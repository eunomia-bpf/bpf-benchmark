xframe159 result

The incoming scalar/stack investigation is recorded for post-0s9h2j,
B at 62a26f3d4a874e4c2c62f944a4cfbae83f0dff6d. Its retained verdict is
refused at the processing limit: 16,777,217 processed, terminal B328589,
472+0 frame bytes, rounded chain 480 bytes. Verification source remains
42fcceacadeccb063f960d8a1beeaca6b036c403. The retained diagnostic counts
88,681 visits to B328545 and 88,679 to B328580. No new generation,
comparison, claim, ordinary load or diagnostic load was performed.

Reconstructed 4,673 incoming annotations at each target after complete
branch snapshots with no intervening call or non-fp store: 2,337 through
B328488 -> B328490, and 2,336 through B328386 -> B328511. Another 1,169
observations per target are excluded from reconstruction: this method
does not reconstruct implicit call/indirect-store effects, or the initial
buffer prefix before a complete snapshot. In particular, iterator records
tracked across a destroy call are not treated as current target facts.
Each included target has 2,346 states after consistent identity renaming.
No difference in scalar identity-equality relations is observed: none at
B328545; R4 and fp-104 share an identity throughout B328580.

The differing recorded value shapes are R8 (only at B328545), fp-280,
fp-288, fp-336, fp-344, fp-352, fp-384, fp-408 (only at B328545), and
fp-472. fp-344 and fp-352 each have 59 numeric values; fp-384 has
four, 6..9. These are spill observations, not identified native counters.
The restored R12 interval stays 0..4294967295 and R13 stays 0..1023.
Equal abstract intervals alone do not establish equal native values.

B328486-B328490 computes fp-280 = (fp-408 != 0). The native P0x1568,
P0x156a, P0x156d and P0x1574 instructions form the test/setne return
sequence. B328952 reads fp-280 after the POP group; both 0 and 1 are
observed at the targets. This Boolean result stays distinct. The native
effects independently prove that the old R12/R13/R14/R15/RBP values are
fully overwritten at P0x157c/157e/1580/1582/1584 before a read. That fact
does not identify one of the differing B spills with one of those P cells.

The static direct-spill traversal accounts for byte-covering writes and
both short and long jumps. It finds overwrites before direct reads for
fp-288/fp-304/fp-328/fp-336/fp-344/fp-352/fp-360/fp-384/fp-408.
It also encounters non-fp loads or calls before those conclusions; their
possible aliases remain explicit in first-access-evidence.json. Direct
read paths exist for fp-280/fp-392/fp-416/fp-472. The traversal includes
both sides of every conditional, without a feasibility claim. B328971's
fp-416 read is a static path with zero visits in this diagnostic. These
facts establish neither native equality nor native deadness for those
spills, so no additional lowering was selected.

Recovered 894baf5b78 on current master as e5fb54e34debe45acbdfab8180247ab757ade2af,
Recover saved-cell lowering for incoming POP state analysis. Evidence
rows were added before its commit; hooks passed. No named request gained,
so the candidate was saved and dropped, without landing. Saved worktree:
/workspaces/kprog-raw/worktrees-saved/kprog-xframe159-20261207T005648Z.
The task worktree is removed. Raw evidence and prior verdicts remain.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Exact next step: recover e5fb54e34debe45acbdfab8180247ab757ade2af in the
next task worktree. Produce the source/LLVM mapping for fp-344, fp-352,
and fp-384 at B328545 using the refused representative, and identify
whether each belongs to an old native register cell or a compiler
expression. Use the P0x157c..1584 overwrite facts to retire only a proved
dead cell before the POP group; preserve fp-280's Boolean result and
all restored values. After an actual lowering change, generate the named
refused representatives, compare each with its retained B, claim and load
each different B once, and land only on a named gain.

Technical blocker to a further production change: the P-to-spill mapping
and alias/lifetime proof for the remaining differing storage are absent
from the retained diagnostic. No infrastructure blocker or background
job remains.
