# Result and exact continuation

Session-cap receipt: 6 proved, 9 open, 0 failing producer families.
88-list advances through immediate-write exclusion with binary-bound poison
constants. Global header-origin/effect closure remains open.
Tracee x86 accepted 0/2 -> 0/2; arm64 accepted 0/2 -> 0/2.
Other applications received no work or census.
Production changes/generations/loads: 0. No production landing.
All sixteen retained artifact digests match pside28.

Exact next step: finish the write-capable effect closure before changing
lowering. Start at evidence.json producer_families, open_family_order and
source_evidence. Smallest direct constructor spans: skbuff.h:2956-2972
(protocol), 2935-2954 (tailroom), 2974-3022 (transport); these still need a
joint admitted-entry proof with the physical88 guard, not just local writes.
For the inherited main dependency, inspect skbuff.c:1223-1241,1287-1306
(trace/drop effects), 1175-1203 (fragment destructor effects), and
2869-2994 plus 2297-2378 (live-header and fragment-reference origins).
The four ubuf completion implementations and separate notification-header
origin have been inventoried; extend their effect closure instead of
assuming every completion receives the live packet header.
Then filter common/program/module kfunc effects using pside27 registrations
and target admission evidence. List poison constants now have direct
executable evidence; do not repeat adjacent-config extraction as that proof.

Every open row names its missing fact. If an admitted history settles the
four guarded helper calls, record P/B/source evidence and keep refusals.
If all fifteen rows close, implement only a source-preserving lowering fact,
regenerate the four still-refused requests in a new task worktree, compare
B with bsame, claim/load each changed B once, and land on a named gain.
No accepted requests need generation or reload.

Raw audit and disassemblies: /workspaces/kprog-raw/pside29/.
No background jobs, load claims, task PIDs or expected finish time.
