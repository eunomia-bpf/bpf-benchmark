# Result and exact continuation

Status: incomplete global proof; four retained refusals; no production landing.
Tracee named counts: x86 0/2 -> 0/2; arm64 0/2 -> 0/2.
Other applications received no work or census. Production changes,
generations and loads: 0. Sixteen artifact hashes match pside19; four
read-only index lookups retain refusal. 54 source excerpts are retained.

New local facts: initial psock clones have fresh socket queue heads and no
parent psock in user_data; the inherited parser callback has no parser
call without a fresh psock, while the verdict actor drops in that case.
TLS read_sock excludes an existing psock, TLS recvmsg consumes psock
messages by payload copy, and the TLS stream-verdict adapter clears
physical88 without setting the strparser flag. ESP-in-TCP and OVPN TCP
reject existing user_data; the MPTCP initializer requires a kernel socket.

Exact next step: close the remaining socket/header lifetime transitions,
then finish the physical88 producer/copy/consumer induction. Start at:
- evidence.json findings clone-callback-entry and restoration-order;
- net/core/sock_map.c:261-321, net/core/skmsg.c:749-800, :888-903,
  :1161-1222 and :1236-1313: trace fresh attachment after an inherited
  callback using the callback actually saved on that attachment;
- net/tls/tls_sw.c:2500-2528, :2580-2599 and :2678-2687,
  net/ipv4/tcp_bpf.c:709-759 and tls_main.c:1085-1101: close overlapping
  psock/TLS restoration and retained header aliases;
- net/tls/tls_strp.c:145-184 and :461-482, then the pside19
  header-copy-callers.txt inventory: close the source of each copied
  physical88 word across destination/list state and flagged parser headers.

The required endpoint remains a complete proof excluding
load_u32(ctx+88) in {2,10}, a proof that physical168 is zero or has socket
provenance on every remaining helper-reaching entry, or one concrete
admitted history meeting both guard conditions. Preserve permitted scalar
mark writes and use the same P bytes. No such complete proof or history is
asserted here. Only an established compiler fact permits lowering changes,
generation, bsame comparison and one claimed load per changed named B.

Raw evidence: /workspaces/kprog-raw/pside20/.
No background jobs, pending PIDs or expected finish times.
The inspection worktree was dropped at 2026-12-04T18:51:14Z.
