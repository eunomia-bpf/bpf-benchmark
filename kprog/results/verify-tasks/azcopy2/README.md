# arm64 Tetragon bounded-copy candidate

Task base: 7dbceb16d4. Verification-tool commit at generation:
c6db3ef927932077af2c9cbe7b9507c483d222f9.
Retained-load verification-tool commit:
7af777daa2130dff6b77289e410a0e3e1cdbb473.

| Application scope | Before accepted | After retained accepted |
| --- | ---: | ---: |
| Tetragon post-Z9ztjU | 0/1 | 0/1 |
| Tetragon post-EeZd6b control | 1/1 | 1/1 |
| Tetragon task scope | 1/2 | 1/2 |
| Tetragon whole application | census-owned | census-owned |

Production changes landed: 0. Newly generated B: 8 across four source
revisions, two named requests each. Stock-verifier loads: 0. The retained
post-Z9ztjU log refuses at B3939 after 16777217 processed instructions;
post-EeZd6b retains acceptance after 3538959. vlog-summary.tsv names them.
Each generated object and its source identity is listed in generations.json.

## Candidate and its compilation boundary

candidate.patch preserves the 118-line draft: a bounded 255-byte copy
function with native 8/4/2/1-byte probe widths and independent fault choices,
and a matcher restoring X8/X10/X11/X12 at the common post-copy comparison.
The native W8 = W9 & 255 preheader is part of the matched sequence.
The helper dispatch requires scalar source X2 and map-value destination X0.
This follows the design's verification step: specialize the faithful
interpreter to P and submit B to the stock verifier.

The first revisions exposed differences between the inspection disassembler
and the generator's disassembler: b.hs versus b.cs, and hexadecimal versus
decimal bit indices. The fourth revision matches the actual parsed program.
emitted-copy.txt records its generated call and register restoration.

The compiled fourth B has only its entry function; candidate4-functions.txt
records that the intended copy function is absent. The next dependency is
visible in the native preheader and existing conditional-select lowering.
P0x548 computes X29 = X10 + X12. P0x554 computes X0 = X29 + (HI ? 1 : 0).
The current KPROG_ARM64_CSEL_PTR_TAG_PATH sets its CINC arm (opcode 29) to
zero even at 64-bit width. ARM64_SIM_RUN_KNOWN_OP3 then takes the scalar
write arm, dropping X0's tag. Thus the following copy dispatch's requirement
X0.tag == ARM64_SIM_TAG_MAP_VALUE is false and the function call is removed.
cinc-provenance.txt preserves both decision and write sites.
This identifies a translation dependency; no P-side defect is established.

## Next step

Preserve the destination's pointer provenance through this 64-bit CINC,
including its conditional +0/+1 arithmetic and unchanged NZCV. Start with
kprog/arm64/arm64_sim_local_bpf.h around the conditional-select dispatch and
kprog/formal/generated/arm64_csel_ptr.h, together with candidate.patch and
post-Z9ztjU-p-preheader.txt. Choose the implementation from current master.
Then generate both requests in a new task worktree, inspect the emitted
copy representation, and load each changed candidate once. Land only with
post-Z9ztjU gaining and post-EeZd6b retaining acceptance.

Raw outputs: /workspaces/kprog-raw/azcopy2/.
Saved worktree patch: /workspaces/kprog-raw/worktrees-saved/kprog-azcopy2-20261203T063723Z/uncommitted.patch.
The task worktree has been dropped; no guest was launched.
