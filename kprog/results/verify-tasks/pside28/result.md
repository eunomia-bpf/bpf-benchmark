# Result and exact continuation

Status: partial producer-proof progress at the session cap; 5 proved, 10 open,
0 failing families. No production change or semantic-invalidity conclusion.
Tracee named counts: x86 0/2 -> 0/2; arm64 0/2 -> 0/2.
Other applications received no work or census.
Production changes, generations and loads: 0; no production landing.
The four retained refusals remain B67/x86 and B106/arm64, R1 scalar.
Sixteen retained artifact digests match pside27; four read-only index lookups.

New local facts: PASS publishes/calls back after bit0; DROP clears before
freeing; redirect backlog clears before forwarding; parser clones have
separate headers; fragment wrappers copy metadata and retain source headers.
These reduce the inherited-callback question to intervening effects and alias
origins rather than excluding callbacks from nearby user_data assignments.
Arm64 vmlinux BTF matches retained BTF; adjacent poison config remains unbound
to the retained executable because no embedded configuration was found.

Exact next step: finish the indirect-call effect edges in 88-parser and
bulk-alias. Start from evidence.json producer_families and source_evidence,
net/core/skmsg.c:544-617,624-645,646-745,957-993,1030-1089, and
include/linux/skmsg.h:508-516. Expand __pskb_pull_tail at
net/core/skbuff.c:2869 and pskb_expand_head at 2297, including allocation,
error, free/destructor and scheduling callbacks. Account for each actual
header reference before bit0/clear; packet-data aliases are not header aliases.
Then filter the effective common/program-specific/module kfunc registrations
from /workspaces/kprog-raw/pside27/kfunc-registrations.txt and
common-kfunc-names.json using retained target admission evidence. Bind the
arm64 poison constant through executable/build provenance, not BTF alone.

All fifteen updated family rows are in evidence.json. For each open row,
prove the missing fact or record a concrete admitted history and source lines.
A source-preserving fact is still required before changing lowering.
If all rows close, regenerate only the four named still-refused requests from
one task worktree; bsame compare, vindex claim/load changed B once, and land
on a gain. Keep each earlier verdict with its generating source and B.

Raw evidence: /workspaces/kprog-raw/pside28/audit.py and evidence.json.
No background generation, loads or pending task PIDs; no expected finish time.
