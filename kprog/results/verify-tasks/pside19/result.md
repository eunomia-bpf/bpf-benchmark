# Result and exact continuation

Status: incomplete proof; four retained refusals; no production landing.

Tracee named counts: x86 0/2 -> 0/2; arm64 0/2 -> 0/2.
Other applications received no work. Production changes, generations and
loads: 0. Sixteen artifact hashes match pside18; four read-only index
lookups retain refusal. 47 source excerpts and four inventories are kept.

Newly discharged local cases: paired install/remove writes in iSCSI TCP,
NVMe TCP and the named indirect SMC installers; scalar propagation of
physical bytes168..175 through the standard clone/copy/morph/wrapper and
named segmentation paths. This does not discharge the global obligation.

Exact next step: close callback/socket-copy and reverse ULP installation
histories before returning to the same-header induction. Start at:
- evidence.json findings callback-copy, tcp-copy-protocol and ulp-order;
- net/core/sock.c:2203-2229, :2473-2487, :2567-2571 and
  include/net/sock.h:448, :570;
- net/ipv4/tcp_minisocks.c:651-675 and tcp_bpf.c:709-759;
- net/ipv4/tcp_ulp.c:130-155, net/tls/tls_main.c:131-139,
  :1047-1101, and net/tls/tls_sw.c:2499-2528, :2678-2687.

Then close retained-header consumers and the source of copied bytes88/168:
net/core/skmsg.c:544-585, net/strparser/strparser.c:96-213, :289-305,
net/core/skbuff.c:1560-1684 and :2147-2154. The raw
header-copy-callers.txt names TLS, fragment and driver propagation sites.
Keep arbitrary permitted scalar mark writes. Do not infer socket provenance
from distinct header identity or from the layout of public __sk_buff.

Required endpoint remains a complete guard-exclusion/provenance proof or
one concrete admitted history satisfying both guard conditions. No such
history is asserted by this receipt. Only a complete fact permits lowering
changes, generation, bsame comparison and one claimed load per changed B.

Raw evidence: /workspaces/kprog-raw/pside19/.
No background jobs, pending PIDs or expected finish times.
The inspection worktree is dropped; continue with a fresh task worktree.
