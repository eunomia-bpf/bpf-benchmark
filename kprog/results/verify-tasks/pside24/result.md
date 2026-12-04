# Result and exact continuation

Status: producer/header step advanced; global proof incomplete;
four retained refusals; no production landing.
Tracee named counts: x86 0/2 -> 0/2; arm64 0/2 -> 0/2.
Other applications received no work or census.
Production changes, generations and loads: 0.
Sixteen retained artifact hashes match pside23; four read-only index lookups
retain refusal. The retained P reads physical88/physical168, and the checker
holds the helper argument scalar at B67 (x86) or B106 (arm64).

New facts: the parser PASS continuation sets ingress bit0 before enqueue;
immediately after this OR its value cannot satisfy P's 2-or-10 guard. The
redirect worker and teardown clear physical88; the egress send function passes
payload iterators. Rekey passes only sk; its TLS anchor source reads
sk_receive_queue, while psock retained headers are in ingress_msg. The direct
scalar mark-store/copy candidate still has no simultaneous cgroup-entry guard.
Physical88 also has TCP sorted-anchor list storage, with explicit scalar
save/restore helpers. These are source-local facts, not a global proof.

Exact next step: complete the physical88 source-word and header-alias induction.
Start from this receipt's parser-flag-setter, ingress-skb-uses,
ingress-msg-uses, refdst-accesses, sorted-anchor, destination-copies and
destination-restores inventories. Follow the redirected head from
net/core/skmsg.c:1129 through :957-992 to :670-745 and :832-840; discharge each
retained header alias rather than treating payload sharing as header sharing.
Use include/linux/skmsg.h:347-420 and net/ipv4/tcp.c:1641-1664 to close the
separate queue sources, including the saved callback invoked by TLS RX rekey
at net/tls/tls_sw.c:2769-2776, :2884-2890 and fresh attachment after inherited
callbacks. Then cover include/net/tcp.h:2162-2177 and the destination
save/restore/copy inventory. Keep pside20's header-copy-caller inventory as
additional input. Either finish the global guard-exclusion/same-byte socket
provenance proof or retain one concrete admitted cgroup history with both
guards. No such endpoint is asserted here. Generation or loading remains
unsupported until a semantics-preserving lowering fact is established.

Raw evidence: /workspaces/kprog-raw/pside24/.
No background jobs, pending PIDs or expected finish times.

The unchanged worktree was dropped at 2026-12-04T19:41:12.528634+00:00.
Saved at /workspaces/kprog-raw/worktrees-saved/kprog-pside24-20261204T194112Z.
