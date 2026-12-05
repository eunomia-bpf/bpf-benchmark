# Result and exact continuation

Acceptance remains 0/1 for x86 Tracee post-3EJcuD. The typed-spill and rounded-frame candidates are unlanded; the indexed B at ecfd38c48c is refused at B127453 / P0x46a6 for a map-value interval.

Final candidate: 558638fe486c4352f60c8c02947267ac18a968a4, worktree /var/tmp/kprog-worktrees/kprog-cptracee14. Its restored predecessor is f3bc92ad05; context/frame change is ecfd38c48cb2794400cc28af6f49dc295684880a.

Generation PID 144902; started at 2026-12-05T19:32:56Z. Expected completion approximately 2026-12-05T19:38Z. This is an estimate, not a deadline. It writes /workspaces/kprog-raw/cptracee14/generate-active.{log,exit,end}, gen-active/, and bsame-active.txt. The generation process alone has the 6 GB limit; no guest has that limit.

Next step:
1. Read generate-active.exit and bsame-active.txt. No job should be restarted while PID 144902 is live. The worktree reaper TTL is three hours from creation; finish saving or landing before that boundary.
2. If same, retain the indexed ecfd38c48c refusal with zero loads. If different, run bash /workspaces/kprog-raw/cptracee14/load-active.sh from this worktree; it compares first, applies claim/lookup/add, and uses separate active-load records. Stop at retained or busy claims.
3. If refused or same, update this receipt, then wt.sh drop cptracee14 to save both candidates. If accepted, wt.sh land cptracee14 and update the receipt. Commit receipt updates with csub/commit.sh.
4. Start the next interval step from refusal-window.txt, refusal-mapping.txt, candidate-reaching-definitions.json, and the preserved generated source. Native P0x467c masks the destination offset with 0x3fff, P0x4682 adds the map base, P0x4694 compares RCX/RDX, and P0x46a6 stores a byte. Establish the source copy-count interval and preserve it through lowering. A genuine semantic refusal remains refused.

The original generation/load pipeline PID 140307 and the first active-generation attempt PID 143481 have finished. Only generation PID 144902 remains. No load is scheduled automatically for the active candidate. After its comparison and any permitted first load, delete only task compiler intermediates and retain all raw logs and objects.
