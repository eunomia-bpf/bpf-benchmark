Landed a9396ba5e1308cdceb74ba4e6798537207d3c524; aframe191 worktree removed.
Production commits:
 b997da8e65 Preserve native halfword intervals across shifted header guards
 eeeb03a14e Keep the guarded native offset through its immediate address addition
 a9396ba5e1 Keep shifted native guards and following addresses on one scalar spill
Evidence openings: b37ad7ba5e, 9e6a24b69d.
post-X3O2c5 accepted; post-dAr0f5 accepted by the same indexed B/context.
Both regenerated at 1088f95793: bsame same as accepted B, digest 29b01e6bc4d2...;
landed generator source matches candidate. New loads: 0.
Tracee 137/169 -> 139/169; arm64 261/349 -> 263/349.
Counts use the supplied census plus the two landed retained acceptances.
Next: generate post-32eXpP at landed source; compare retained B; if different,
claim and load once, then record verdict. Later candidate patches saved under
/workspaces/kprog-raw/aframe195/ are already included in the landed source.
Raw outputs: /workspaces/kprog-raw/aframe195/.
Blockers: none. Background jobs: none.
