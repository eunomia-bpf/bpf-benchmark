# Result and exact continuation

Status: physical entry contract resolved; global proof incomplete;
four retained refusals; no production landing.
Tracee named counts: x86 0/2 -> 0/2; arm64 0/2 -> 0/2.
Other applications received no work or census.
Production changes, generations and loads: 0.
Sixteen artifact hashes match pside22; four read-only index lookups retain
refusal. Thirty-four source excerpts and an in-tree callback inventory are
retained in evidence.json.

The current source and documentation select physical struct sk_buff on both
architectures. P reads physical88 and physical168. Public __sk_buff.sk at
numeric168 is a separate representation; no same-value replacement follows.
The retained checker state remains scalar at B67 (x86) and B106 (arm64).

New continuation fact: TLS RX key update reuses its parser context, skips
callback installation and invokes the saved callback through
net/tls/tls_sw.c:2769-2776 and :2884-2890. Include that invocation in callback
closure; data-ready delivery and teardown alone do not cover it.
The source header-copy implementation propagates the source destination
word and scalar header group. Its source-header invariant remains open.

Exact next step: continue the physical88 producer/copy/consumer proof using
pside20's header-copy inventory, with the callback inventory and rekey
excerpts in this receipt. Start from net/tls/tls_strp.c:461-482
(tcp_recv_skb source of the copied anchor), net/core/skbuff.c:1560-1602,
include/net/dst.h:289-300, and net/tls/tls_sw.c:2769-2776, :2884-2890.
Close fresh psock attachment after inherited callbacks using
net/core/sock_map.c:261-321 and net/core/skmsg.c:1161-1222.
The required endpoint remains a complete guard-exclusion or same-byte
socket-provenance proof, or one concrete admitted history. None is asserted.
Use the physical entry contract already established here as the premise.
No regeneration or load is supported until a semantics-preserving fact is
established. Preserve the recorded verdicts with their retained B.

Raw evidence: /workspaces/kprog-raw/pside23/.
No background jobs, pending PIDs or expected finish times.

The unchanged worktree was dropped at 2026-12-04T19:21:46Z; saved at
`/workspaces/kprog-raw/worktrees-saved/kprog-pside23-20261204T192146Z`.
