# Result and exact continuation

Status: producer-family classification recorded: 5 proved local facts and
10 open joint-entry/effect obligations. Admitted-path closure remains open.
No production landing or semantic-invalidity conclusion.
Tracee named counts: x86 0/2 -> 0/2; arm64 0/2 -> 0/2.
Other applications received no work or census.
Production changes, program generations and program loads: 0.
Four read-only index lookups retain refusal; sixteen artifact hashes match
pside25. B67 (x86) and B106 (arm64) retain scalar R1 at bpf_sk_fullsock.

New evidence: common kfunc registrations and packet-data boundary of SKB
dynptr operations; SK_SKB context casts do not permit direct kernel-header
stores; fresh psock ULP/user-data admission and TCP-only parser attachment;
production callback candidate stores across drivers, filesystems and net;
fragment wrapping copies source metadata into the new head.

Exact next step: discharge 88-parser and bulk-alias, starting with the finite
callback candidates. For each actual callback installation that can survive
sk_psock_init's sk_user_data==NULL and no-ULP tests and the parser's TCP test,
prove its target cannot read/publish the current parser header before clear or
bit0 tagging. Track restoration and socket cloning rather than assuming a
nearby user-data assignment lasts for the callback's full lifetime.
Start with /workspaces/kprog-raw/pside27/callback-ownership-candidates.json
and /workspaces/kprog-raw/pside27/data-ready-all-writers.json;
net/core/skmsg.c:749-800,1109-1221; net/core/sock_map.c:245-321;
net/core/skbuff.c:1648-1667; net/strparser/strparser.c:104-218,280-307.
Compose with the effective common kfunc effect closure from that raw directory's
kfunc-registrations.txt and common-kfunc-names.json, accounting for target
configuration/module admission and indirect effects. Local dynptr/cast facts
are in evidence.json source windows for helpers.c:1881-1993,2807-2926 and
verifier.c:7412-7438,13530-13549,14018-14023.

The partition is not a complete admitted-path proof. No concrete admitted
history satisfying both guards was established. Generation/loading depend on
a source-preserving fact. If all rows are proved, regenerate the four requests,
compare with bsame.py, claim/load changed B once through vindex, and land on a
gain. If an admitted history fails the required implication, record precise
source/P/B/checker evidence and retain the ordinary refusal.

Raw evidence: /workspaces/kprog-raw/pside27/.
No background generation, loads or pending task PIDs; no expected finish time.

The inspection worktree was dropped at 2026-12-05T05:55:43Z with an empty
tracked diff; its saved status is in
/workspaces/kprog-raw/worktrees-saved/kprog-pside27-20261205T055543Z/.
