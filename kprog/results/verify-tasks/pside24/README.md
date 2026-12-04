# Producer, queue and header-copy audit

The four named requests retain their original static-checker refusals. This
session advances the producer/header analysis with the TLS RX rekey callback
included. The global input-domain proof and a concrete admitted history remain
unestablished. No production change is supported by the facts established here.

| Application | Architecture | Named accepted before | Named accepted after |
| --- | --- | --- | --- |
| Tracee | x86 | 0/2 | 0/2 |
| Tracee | arm64 | 0/2 | 0/2 |

Other applications received no generation, load or census.

## Retained P, B and checker evidence

| Requests | P instructions | B refusal | Checker state |
| --- | --- | --- | --- |
| post-Kz5ys3, post-v5OkZx | Read u32 at argument+88; test `(value \| 8) == 10`; read u64 at +168; test nonzero; call bpf_sk_fullsock | B67 | R1 scalar, expected socket type; 65 processed instructions; 128 B stack |
| post-Xpuai5, post-l4q9XW | Same offsets and tests, then bpf_sk_fullsock | B106 | R1 scalar, expected socket type; 96 processed instructions; 136 B stack |

The current entry contract supplies physical struct sk_buff. Retained target BTF
layouts place sk at physical24 and scalar mark/inner-header metadata at
physical168. Public __sk_buff.sk at numeric168 belongs to another representation.
A nonzero interval supplies no socket provenance. The cgroup entry source sets
skb.sk before running the program array and restores it afterward
(kernel/bpf/cgroup.c:1561-1624); it supplies no replacement for P's +168 load.
The faithful-interpreter requirement remains kprog/docs/design.md:104-110.

Generation source: 546f11a2606df9668d100723e8162be6c2b94dba.
Verification source used by the retained loads:
508fd438b146880fc4b7de0b44b8087745cb7257.

## Producer cases checked this session

The parser-flag setter inventory has one call site,
net/core/skmsg.c:1129. It follows the stream verdict and physical88 clear. In
the PASS continuation, :1045 sets ingress bit0. Immediately after that OR the
low u32 is odd and cannot be 2 or 10, regardless of physical168. This excludes
that point as the requested history; later callee and alias states still need
their own argument.

The REDIRECT continuation retains the head in another psock's ingress_skb
(:957-992). The worker reads parser offsets, records ingress, clears physical88
and then invokes the handler (:670-722). An EAGAIN retry assigns socket and
ingress without restoring the parser flag. Its egress send routine passes
payload kvec/bvec iterators to sendmsg (net/core/skbuff.c:3305-3407).
Teardown clears physical88 before dropping a queued head (:832-840). The eleven
in-tree ingress_skb field references are retained as an inventory. These local
boundaries do not establish every header alias between producer and clear.

The direct nonzero physical168 candidate is scalar mark production and copying.
The context converter emits four-byte mark stores
(net/core/filter.c:9813-9822), and __copy_skb_header copies mark and the inner
header fields (net/core/skbuff.c:1560-1602). Stream programs themselves have
mark access declined by sk_skb_is_valid_access (:9488-9524). Neither a scalar
mark write nor its copied value supplies the missing simultaneous physical88
guard at a cgroup entry. No concrete admitted history is claimed.

## Rekey and copied-header boundary

TLS RX rekey invokes ctx.saved_data_ready with the socket
(net/tls/tls_sw.c:2769-2776, :2884-2890). The saved callback may resolve the
current psock or delegate again under TLS RX. That invocation does not carry
an skb argument. The TLS anchor's named source is tcp_recv_skb
(net/tls/tls_strp.c:461-482), which selects sk_receive_queue
(net/ipv4/tcp.c:1641-1664). Retained psock message headers instead reside in
ingress_msg (include/linux/skmsg.h:347-420); the named reader copies page data
(net/core/skmsg.c:412-497) or checks FIN (net/ipv4/tcp_bpf.c:203-218).
These direct transitions supply no transfer of that retained header into the
TLS anchor source. Full callback restoration and alias closure remains open.

The stream parser clones input and detaches its head before rcv_msg
(net/strparser/strparser.c:169-188, :294-301). __skb_clone copies header metadata
into a distinct header and shares payload storage
(net/core/skbuff.c:1611-1641). Header identity and payload sharing are therefore
separate obligations. Physical88 also overlays TCP's sorted-anchor list;
include/net/tcp.h:2162-2177 explicitly documents the storage reuse and supplies
zero/save/restore helpers. The retained 47 destination-word references and 15
sorted-anchor references identify this extra producer/copy surface. A copied
or restored scalar word requires its source-word invariant.

## Evidence and continuation

The evidence contains exact retained P disassembly, B refusal excerpts, object,
context and log paths, digests, source excerpts and field/accessor inventories.
All sixteen retained artifact hashes match pside23. Four read-only index lookups
retain refusal. Source files checked against the pinned kernel HEAD match
7647a62dea39f0515785a55c1afd64ba8b1456bf.

Production changes, generations and loads: 0. No production landing. The
remaining global guard-exclusion or same-byte socket-provenance proof is not
established, and P is not classified as semantically invalid by this receipt.
The exact continuation is in result.md. Raw audit scripts, inventories and
lookup records are retained at /workspaces/kprog-raw/pside24/.

The unchanged worktree was dropped at 2026-12-04T19:41:12.528634+00:00.
Saved at /workspaces/kprog-raw/worktrees-saved/kprog-pside24-20261204T194112Z.
