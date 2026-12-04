# Parser-header ownership and helper argument audit

The four named Tracee B retain their recorded refusals. This session traced
parser-header aliases, the message and send queues, callbacks and all five
named protocol consumers. It established local ownership and guard facts;
the complete admitted-entry proof remains open. No compiler fact was added.

| Application | Architecture | Named accepted before | After |
| --- | --- | --- | --- |
| Tracee | x86 | 0/2 | 0/2 |
| Tracee | arm64 | 0/2 | 0/2 |

Production changes, new generations and new loads: zero. Application-wide
counts remain with the coordinator's census. Each historical acceptance or
refusal stays attached to its own B and generation source.

## Retained instruction and checker evidence

Generation source: 546f11a2606df9668d100723e8162be6c2b94dba.
Verification source: 508fd438b146880fc4b7de0b44b8087745cb7257.
Inspected kernel source: 7647a62dea39f0515785a55c1afd64ba8b1456bf.

Let a=load_u32(ctx+88), w=load_u64(ctx+168). P reaches bpf_sk_fullsock
only if (a|8)==10 and w!=0, equivalently a in {2,10} and w!=0.
Both target layouts put scalar mark and inner-header metadata at168..175;
the physical socket field is at24. The public __sk_buff layout is a separate
interface. No socket-pointer fact for w follows from its width or nonzero test.

For post-Kz5ys3 and post-v5OkZx, the retained P loads a at0x11 and w at0x28,
and calls the helper through relocation0x39. B is refused at B67 with
R1=scalar(umin=1), 65 processed instructions and stack128.
For post-Xpuai5 and post-l4q9XW, the corresponding loads use +0x58 and +0xa8
and the helper relocation is0x30. B is refused at B106 with
R1=scalar(umin=1), 96 processed instructions and stack136.
The helper expects sock_common, sock, tcp_sock or xdp_sock.

All four P/B/context/log hash sets matched the predecessor. Four read-only
index lookups returned the retained refusals. There was no new B requiring
bsame.py, claim/add or a load. evidence.json keeps the instruction excerpts,
artifact paths, hashes, index results and exact source ranges.

## Parser-header and consumer cases

1. Header identity: strparser clones orig_skb at strparser.c:171 and uses
   a distinct wrapper when a frag_list requires it (:152). __skb_clone
   constructs a separate header and shares packet storage (skbuff.c:1611-1642).
   Header bytes88 and168 are not in that shared storage. Before rcv_msg,
   strparser detaches skb_head (:295-301); a new head resets skb_nextp.
2. PASS: sk_psock_strp_read sets the parser bit after stream_verdict
   (skmsg.c:1125-1133). __SK_PASS then sets the ingress bit (:1045), making
   a odd. That state cannot satisfy a in {2,10}, irrespective of mark.
   A direct PASS transfers the header to msg->skb (:580).
3. Ingress redirection: a redirect carrying the ingress bit is also odd.
   Queued ingress reads parser offsets and clears the union before handling
   the header (:695-715). It retains a header reference only for the sk_msg
   lifetime, and the payload is exposed through scatterlist entries.
4. Egress redirection: the target's ingress_skb owns the queued header
   (:989). The same worker clears the union before sk_psock_handle_skb.
   skb_send_sock builds kvec/bvec payload iterators (skbuff.c:3305-3381),
   rather than passing this header to the target's networking stack.
   An EAGAIN retry calls skb_bpf_set_redir (:722), which overwrites the word
   with a socket pointer and the ingress bit, without restoring the parser bit.
5. Message readers: TCP, UDP, Unix, vsock and TLS call sk_msg_recvmsg or
   __sk_msg_recvmsg. The common reader copies pages to the output iterator
   (skmsg.c:412-505); consume_skb releases msg->skb. TCP's FIN inspection
   reads TCP control metadata (tcp_bpf.c:203-219). TLS's fallback reads
   psock messages through sk_msg_recvmsg (tls_sw.c:2096).
6. Callbacks and disposal: sk_psock_data_ready receives a socket, not the
   header. sock_def_readable wakes waiters. The TLS wrapper uses its parser
   and message readiness paths. Message purge consumes the header; skb queue
   purge first clears redirection (skmsg.c:817-842). KCM and espintcp reject
   an occupied sk_user_data slot; psock initialization rejects an occupied
   slot or existing ULP. These checks describe their local install ordering.

## Scope of the proof obligation

The cases above exclude the guard in the recorded PASS/ingress states and
show the clear-before-send ordering in the enumerated egress consumers.
They do not prove that every admitted cgroup entry has (a&2)==0, nor do they
provide a concrete admitted history satisfying the helper guard. In
particular, the complete live-alias/callback-install boundary and the
initialization, destination/list and generic header-copy induction have not
been established. An inventory of field-name occurrences is not that proof.

Nine fresh source inventories and 64 exact source excerpts support the
case analysis. The callback assignment inventory includes unrelated socket
families; it is not a list of admissible psock callback targets. ICMP and
IP-options restore their previously saved destination word. OVS/sch_frag
copy saved destination state. These propagation facts remain premises of
the global induction, not a new socket provenance relation at168.

The full-tree callback-field inventory contains 271 references in 84 files,
excluding tools and Documentation. It exposes callback replacement through
field addresses: smc_clcsock_replace_cb writes *target_cb, and af_smc passes
&clcsk->sk_data_ready (:909, :2670). Direct-assignment patterns alone miss
that operation. Drivers such as iSCSI TCP and NVMe TCP also install callbacks.
These examples store sk_user_data first, which excludes a subsequent psock
initialization. Their complete install/remove/ownership histories remain
unproved; neither callback coexistence nor header reinjection is asserted.

Earlier cgroup programs can write physical mark. The analysis therefore
retains that scalar freedom. The same-byte lowering obligation remains:
prove guard exclusion on the complete admitted domain, or prove socket
provenance for the same word, or establish one concrete admitted history
that explains a genuine semantic refusal. No such complete proof or history
was established here. The four checker refusals remain recorded.

result.md names the exact next boundary. Raw evidence is under
/workspaces/kprog-raw/pside18/.
