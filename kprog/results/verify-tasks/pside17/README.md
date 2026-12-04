# Entry-union bit and ownership audit

The four retained Tracee B keep their recorded refusals. This session narrowed
the source-interface obligation and recorded additional source evidence.
Neither a complete admitted-domain proof nor a concrete admitted entry history
satisfying P's helper guard was established. No compiler fact was introduced.

| Application | Architecture | Named accepted before | After |
| --- | --- | --- | --- |
| Tracee | x86 | 0/2 | 0/2 |
| Tracee | arm64 | 0/2 | 0/2 |

Production changes, new generations and new loads: zero. Application-wide
counts remain with the coordinator's census.

## Retained instruction evidence

Generation source: 546f11a2606df9668d100723e8162be6c2b94dba.
Verification source: 508fd438b146880fc4b7de0b44b8087745cb7257.
Kernel source inspected: 7647a62dea39f0515785a55c1afd64ba8b1456bf.

For post-Kz5ys3 and post-v5OkZx, P reads u32 at entry+0x58,
ORs with 8, compares with 10, then reads u64 at entry+0xa8,
checks nonzero and passes that word to bpf_sk_fullsock. B is refused
at B67, R1=scalar(umin=1), with 65 processed instructions.

For post-Xpuai5 and post-l4q9XW, P performs the corresponding
loads at +0x58 and +0xa8; the helper relocation is at 0x30.
B is refused at B106, R1=scalar(umin=1), with 96 processed instructions.
The helper requires sock_common, sock, tcp_sock or xdp_sock.

All four P, B, context and log hash sets matched the predecessor receipt.
Four read-only index lookups returned refused. evidence.json retains the
instruction excerpts, artifact paths, hashes, lookup results and source ranges.

## New reduction and coverage

Let a=load_u32(ctx+88). P's comparison admits exactly a in {2,10},
so either admitted value has bit 1 set. A complete entry invariant
(a & 2)==0 would exclude this helper path independently of scalar mark
writes at physical168. That sufficient invariant remains an obligation.

The source inventory contains 131 union-name references across 37 files.
A separate full-tree inventory adds 15 tcp_tsorted_anchor references.
The declaration at include/linux/skbuff.h:919-929 overlays _skb_refdst,
_sk_redir and tcp_tsorted_anchor. The earlier destination/socket split
did not enumerate the list-link interpretation.

Destination setters store a dst_entry pointer, optionally ORed with
SKB_DST_NOREF. Destination copies and save/restore propagate the word.
TCP list operations store next pointers; list_del writes LIST_POISON1 to
next, while LIST_POISON2 belongs to prev. The inspected local build
configurations use poison delta 0xdead000000000000. These local representation
facts and inventories do not establish complete mutation/reachability closure.
Configuration hashes are retained without asserting their association with
the earlier retained target artifacts.

The only named call to skb_bpf_set_strparser is net/core/skmsg.c:1129.
It follows a union clear and stream_verdict execution.
net/core/sock_map.c:305-315 requires TCP before starting that parser.
net/strparser/strparser.c:169-207 constructs message headers with skb_clone;
at :295-301 it detaches skb_head before transferring the message to rcv_msg.

sk_psock_verdict_apply has three local disposal paths: PASS places the
header in message/ingress queues, REDIRECT queues it on the target psock,
and DROP clears the union and releases it. The ingress worker clears the
union at net/core/skmsg.c:712 before handling or socket send and restores
redirection metadata on a retry at :722.

The direct PASS path retains the header in msg->skb.
__sk_msg_recvmsg copies scatterlist payload using copy_page_to_iter;
__sk_msg_free consumes msg->skb. Parser recvmsg reads TCP flags and
copied-sequence accounting. skb_send_sock constructs payload iterators for
sendmsg rather than passing the original skb header.
The receipt includes 34 queue-name references and 14 queue-API references,
plus the cross-protocol reader inventory and 32 exact source excerpts.

## Remaining obligation

A local parser setter state with bit 1 set is not a concrete cgroup entry
history. Complete exclusion must cover every live alias of the parsed header,
data-ready callbacks, redirection to other supported socket protocols,
queue consumers, retries and header copies. Scalar mark writes remain allowed.

The source facts above narrow that ownership boundary without declaring it
closed. Same-byte compiler reads and the four retained refusals remain.
result.md identifies the next boundary and source files.
