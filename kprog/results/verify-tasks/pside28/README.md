# Parser publication order and header-copy boundary

The named Tracee requests retain their recorded refusals. This session narrowed
88-parser and bulk-alias through direct source ordering and header identity.
The fifteen-family classification remains 5 proved, 10 open, 0 failing.
No concrete admitted history satisfying both P guards was established.

| Application | Architecture | Accepted before | Accepted after |
| --- | --- | --- | --- |
| Tracee | x86 | 0/2 | 0/2 |
| Tracee | arm64 | 0/2 | 0/2 |

Production changes, generations and loads: 0. Other applications received no
work or census. Four read-only verdict-index lookups retain refusal; sixteen
P/B/context/log digests match pside27. Source inspection covers 29 windows in
13 files, each matching kernel HEAD 7647a62dea39f0515785a55c1afd64ba8b1456bf.

## Local results

In net/core/skmsg.c, the direct PASS branch sets ingress bit0 at 1045 before
publication as msg->skb and invocation of sk_psock_data_ready at 580-583.
The direct DROP branch clears redirect metadata at 1083 before tcp_eat_skb
and sock_drop. The REDIRECT branch queues the header at 989; backlog clears
metadata at 712 before forwarding through sk_psock_handle_skb at 716.
These orders apply to the explicit callback call regardless of whether its
identity was inherited or restored. Effects of intervening calls remain open.

The parser clones the input at net/strparser/strparser.c:171.
net/core/skbuff.c:2101-2127 obtains a distinct header, and __skb_clone at
1611-1641 copies metadata into that header while sharing packet storage.
Packet-data sharing alone therefore does not alias either loaded header word.
alloc_skb_for_msg at 1648-1665 copies source metadata and retains the source
header in frag_list. Completion clears strp->skb_head before rcv_msg at
strparser.c:296-301. Source header identities and copied word invariants still
require composition across every external reference origin.

__copy_skb_header copies cb, the destination word, and the headers group at
skbuff.c:1565-1575. Its destination copy maps to 88-copy; its headers-group
copy maps to 168-copy. skb_to_sgvec at 5218-5312 constructs mappings into
packet bytes and fragments. The explicit msg->skb reference at skmsg.c:580
is a distinct header-reference publication boundary.

Socket cloning clears NOCOPY user_data at net/core/sock.c:2567-2571.
This does not imply callback identity was reset. Restoration/clone windows
for SMC, OCFS2 and RDS are retained in evidence.json rather than treating
nearby user_data writes as lifetime-wide exclusion proofs.

## Target and verdict provenance

The arm64 vmlinux .BTF equals the retained target BTF byte for byte; SHA256 is
7480b3e2929d56059186bf117aa5121861354abd0e8d2f1f4253d19498566338.
Adjacent x86/arm64 build configs both specify poison base 0xdead000000000000,
which gives LIST_POISON1 low32 0x100. No embedded config was found in arm64
vmlinux, so the adjacent config does not yet bind that constant to the retained
executable. BTF equality establishes the layout identity only.

P reads u32 at physical88, tests (value | 8) == 10, then passes a nonzero u64
from physical168 to bpf_sk_fullsock. Both layouts put the socket at physical24;
physical168 overlaps mark/reserved_tailroom and inner-header scalar fields.

| Requests | Refusal | Checker state |
| --- | --- | --- |
| post-Kz5ys3, post-v5OkZx | B67 | R1 scalar; socket type expected; 65 instructions; 128 B stack |
| post-Xpuai5, post-l4q9XW | B106 | R1 scalar; socket type expected; 96 instructions; 136 B stack |

Generation source: 546f11a2606df9668d100723e8162be6c2b94dba.
Retained verification source: 508fd438b146880fc4b7de0b44b8087745cb7257.
Exact P instructions, B refusal excerpts, lookup output and artifact digests
are in evidence.json. The source-preservation contract remains design.md:104-110.

The evidence includes all fifteen family rows, each with its retained local
fact and exact missing obligation. The parser row now separates explicit
publication ordering from indirect-call effects. The bulk-alias row identifies
header copies, packet mappings and header-reference publication separately.
Global admitted-path closure and semantic-invalidity classification remain open.
Raw artifacts and reproducible audit: /workspaces/kprog-raw/pside28/.
Continuation: result.md.
