# Callback lifetime and scalar-header propagation audit

The four named Tracee requests retain their recorded stock-checker refusals.
This session established local callback installation/removal pairings and
the propagation of bytes 168 through the standard header-copy functions.
The global admitted-entry proof remains incomplete. No compiler fact was
introduced and no program was generated or loaded.

| Application | Architecture | Named accepted before | Named accepted after |
| --- | --- | --- | --- |
| Tracee | x86 | 0/2 | 0/2 |
| Tracee | arm64 | 0/2 | 0/2 |

These are named-request counts. Other applications received no work.

## Retained instruction and checker evidence

The retained generation source is 546f11a2606df9668d100723e8162be6c2b94dba.
The retained verification source is 508fd438b146880fc4b7de0b44b8087745cb7257.
evidence.json records each P object, B object, request context and log,
their current hashes, the P instructions, and the B refusal excerpt.
All sixteen artifact hashes match pside18. Four read-only verdict-index
lookups return the retained refusals.

| Requests | Refusing B instruction | Checker state | Processed | Stack |
| --- | --- | --- | --- | --- |
| post-Kz5ys3, post-v5OkZx | 67: call bpf_sk_fullsock | R1 scalar, expected socket type | 65 | 128 B |
| post-Xpuai5, post-l4q9XW | 106: call bpf_sk_fullsock | R1 scalar, expected socket type | 96 | 136 B |

P reads its guard at physical offset 88 and the helper argument at physical
offset 168. Both target layouts recorded by pside16 place physical mark at
168, inner protocol at 172 and inner transport header at 174. The actual
socket field is at physical 24. The public context layout is distinct.

## Callback installation and lifetime findings

The iSCSI TCP and NVMe TCP installers set user_data, save the callback and
replace it within one callback write lock. Their removal functions restore
the saved callback and clear user_data within that lock. The named indirect
SMC installers and restoration sites use the same local pairing. These
facts close the local transition, rather than the entire socket lifetime.

Socket copying is an additional boundary. sock_copy copies the portions
surrounding sk_dontcopy; sk_data_ready is in the copied socket fields.
sk_clone clears user_data when its NOCOPY flag is present. A direct callback
assignment inventory therefore omits relevant copy transitions.
tcp_bpf_clone restores sk_prot for its named protocol-array case; it does
not assign sk_data_ready. No admitted cgroup history follows from these
source facts alone.

The current x86 and arm64 build configuration snapshots contain no SMC or
KCM enablement; iSCSI TCP, NVMe TCP and TLS are modules. These snapshots do
not establish module availability at the retained loads and were not used
to narrow the admitted input domain.

The psock initializer rejects an existing ULP. In the other order,
__tcp_set_ulp checks an existing ULP and invokes its initializer; the named
tls_init body checks ESTABLISHED and creates the context under the callback
lock. These setter bodies provide no symmetric psock exclusion.
tcp_bpf_update_proto explicitly handles an existing ULP on restoration.
The reverse-order protocol and callback lifetime remains an obligation,
rather than evidence of header reinjection.

## Header-copy findings

__copy_skb_header copies the headers group, which includes mark,
inner_protocol and inner_transport_header. __skb_clone, skb_morph,
alloc_skb_for_msg and skb_copy_header propagate those scalar bytes.
The named skb_copy, __pskb_copy_fclone, skb_copy_expand and segmentation
sites also call those functions. The 17-reference caller inventory adds
TLS, fragment and driver callers to the core cases.

Distinct header identity therefore does not imply zero bytes at 168 and
does not give those bytes socket provenance. strp_recv clones the original
header and detaches skb_head before rcv_msg. The message enqueue path may
retain that resulting header with skb_get, then invoke a saved callback
with the socket. A complete proof must close those retained header aliases
and the socket-copy/callback lifetime together.

## Outcome and remaining obligation

47 pinned source excerpts and four textual inventories are retained in
evidence.json and /workspaces/kprog-raw/pside19/. Textual inventories are
source navigation evidence, not an exhaustive alias proof.

Neither guard exclusion on every admitted entry nor socket provenance for
the same bytes on every helper-reaching entry has been proven. No concrete
admitted history satisfying both guard conditions was established.
The four refusals remain recorded with their original B and source commits.
The named proof step is incomplete; result.md gives the exact continuation.
Production changes: 0. Generations: 0. Loads: 0. Background jobs: 0.
