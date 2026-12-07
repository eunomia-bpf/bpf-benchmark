xframe162: stack-SP branch incoming-state evidence

Restored candidate 30582e4bc4 in one task worktree, then saved and dropped it.
Saved production commit eead372863: Recover retained stack-frame lowering for branch state analysis.
Saved test commit 350413f977: Recover retained frame-lowering unit coverage.
Six targeted unit tests passed. No production change landed.

B at 30582e4bc4 retains its indexed refusal: 16,777,217 processed,
terminal B329015; frame 472 B, rounded chain 480 B. The existing log was
summarized with vlog.py. No B generation, comparison, claim, load or new
capture was performed: no new lowering was selected during this step.

Retained visits: B543 body 16,687,008; line 5797 2,417,010;
B329160 and B329161 142,282 each. There is no new after measurement.
Each target has 5,859 reconstructed incoming observations, 2,704 excluded
observations and 5,427 identity-independent shapes. Covered R9 is always
-168, so the observed branch successor is B329458. The branch represents
P0x1577's epilogue. Coverage does not establish R9 for every recorded visit.

Five differing channels have direct later machine reads: R5 -> B329489 and
fp-296 low32 -> B329481 (P0x157b POP); fp-264 -> B329763 and fp-280 ->
B329764 (P0x1585 return); fp-416 -> B329783 (caller P0x4b3 load).
Their projection has 159 shapes at each target (R4 precedes the fp-416 store).
Other spill paths meet opaque calls; the analysis makes no dead-value claim
for those paths. Shapes are abstract descriptions, not runtime equalities
or evidence that the checker must include one complete state in another.

Observed definitions: R5 B329141, fp-264 B329143, fp-280 B329138,
fp-296 low32 B329154 (2,704 observations each); the remaining 3,155 start
at snapshots. fp-416 is written by B329160 in all 5,859 covered observations.
Nearby source attribution at P0x156a is not a defining-P-value proof.
The measured result is live-channel multiplicity at the epilogue branch;
its precise value/tag relationship remains the technical blocker to a change.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33, application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19, application 132/165 -> 132/165.

Exact next step: restore eead372863 and 350413f977; trace the five channels
back through their observed definitions and snapshot predecessors to native
saved-value/tag channels. Prove the relationship through P0x157b/0x1585 and
caller P0x4b3, then select a semantics-preserving branch lowering. Generate
the refused representatives, compare with bsame.py and claim/load each
changed B once; land on a named gain. No background job remains.
Raw evidence: /workspaces/kprog-raw/xframe162/.
Worktree saved: /workspaces/kprog-raw/worktrees-saved/kprog-xframe162-20261207T015438Z.
Task compiler intermediates under /var/tmp/kprog-tmp/xframe162 were removed.
