# Physical source-word and header ownership audit

The four named Tracee requests retain their recorded refusals. The direct
message-reader routes and four TCP save/restore windows now have source evidence.
The global header-alias induction remains open. The resulting source facts
support keeping the existing scalar type at the helper argument.

| Application | Architecture | Named accepted before | Named accepted after |
| --- | --- | --- | --- |
| Tracee | x86 | 0/2 | 0/2 |
| Tracee | arm64 | 0/2 | 0/2 |

Other applications received no generation, load or census. Production changes,
program generations and program loads: 0. Four read-only index lookups retain
refusal, and all sixteen P/B/context/log hashes match pside24.

## Retained instructions and checker state

| Requests | Retained P | B refusal | Checker state |
| --- | --- | --- | --- |
| post-Kz5ys3, post-v5OkZx | Read u32 at argument+88; test `(value \| 8) == 10`; read nonzero u64 at +168; call bpf_sk_fullsock | B67 | R1 scalar, expected socket type; 65 processed instructions; 128 B stack |
| post-Xpuai5, post-l4q9XW | Same physical loads and tests, then bpf_sk_fullsock | B106 | R1 scalar, expected socket type; 96 processed instructions; 136 B stack |

The exact P instructions and B refusal excerpts are retained in evidence.json.
The retained target layouts put sk at physical24, and scalar mark/inner-header
metadata at physical168. Public __sk_buff.sk at numeric168 is a different
representation. The guard requires the entire u32 at physical88 to be 2 or 10;
its necessary low-bit pattern is 2. These guards establish no socket provenance.
Generation source: 546f11a2606df9668d100723e8162be6c2b94dba.
Retained verification source: 508fd438b146880fc4b7de0b44b8087745cb7257.
The faithful-interpreter contract is kprog/docs/design.md:104-110.

## Source-word and alias cases

The exact-word inventories contain 10 _sk_redir references, 47 _skb_refdst
references and 15 tcp_tsorted_anchor references. They classify named-member
uses; an inventory is not an alias-completeness proof.

The direct ingress_msg/accessor inventory resolves retained-header reads to
__sk_msg_recvmsg payload copying, tcp_bpf FIN inspection, and size/readability
queries. Dequeue completion and purge consume the header. The sole
sk_msg_xfer_full caller transfers TLS TX msg_encrypted objects, rather than an
ingress_msg element (net/tls/tls_sw.c:718-719). This closes those direct reader
routes as a source of header transfer into sk_receive_queue.

Header identity is explicit: skb_get increments the same header's reference;
__skb_clone creates a distinct header with users=1 and shared payload. The
stream parser clones input before delivery and detaches skb_head before rcv_msg.
alloc_skb_for_msg creates a new head and copies the old head's metadata. The
PASS continuation sets ingress bit0; the REDIRECT worker clears physical88
before its handler, as retained in pside24. Composing these points still needs
the pre-setter escape and callback ownership argument.

The direct TLS stream-verdict route clears physical88 before its program call
and contains no parser-bit setter (net/core/skmsg.c:1009-1026). Its receive caller
copies plaintext or transfers the redirected header. TLS copy/detach sites
preserve source header state; the anchor queue source is tcp_recv_skb from
sk_receive_queue. Fresh sk_psock_init rejects an existing ULP and initializes
fresh queues; start/stop restore callback pointers. These statements leave the
ownership of inherited callback targets as a separate obligation.

All four TCP sorted save/restore callers are recorded: the timestamp callback,
tcp_transmit_skb, the retransmission copy, and the SYN/ACK copy. Their temporary
zero is present during the callback/copy; restoration recovers the saved source
word. This reduces their argument to the source-word invariant. The overlay
also requires member position: LIST_POISON1 is +0x100 and belongs to next at
physical88; LIST_POISON2 is +0x122 and belongs to prev at the following pointer
word. Both share the configured poison base, whose x86 value is recorded.

The direct sk_skb_func_proto switch delegates to bpf_sk_base_func_proto and
then bpf_base_func_proto. The local SK_SKB kfunc registration includes
bpf_dynptr_from_skb. The direct switch alone therefore does not close pre-setter
header escape. A global guard-exclusion proof and a concrete admitted history
with both guards remain unestablished.

## Retained evidence and continuation

Raw output: /workspaces/kprog-raw/pside25/. The evidence records 56 source
windows across 22 files matching kernel HEAD
7647a62dea39f0515785a55c1afd64ba8b1456bf, inventories, artifact digests and lookup
results. Layouts are the retained pside16 extractions carried by pside24.
The exact next step and starting files are in result.md. Four refusals remain;
source semantic invalidity is not established by this receipt.

The task worktree was dropped at 2026-12-05T05:26:56Z with an empty tracked diff;
its saved status is under /workspaces/kprog-raw/worktrees-saved/
kprog-pside25-20261205T052656Z/.
