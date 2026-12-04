# Physical entry contract and callback audit

The current documented entry contract passes the physical `struct sk_buff`
address to P on both architectures. This settles which representation the
four named requests read. It does not establish the remaining value invariant
for those bytes. The global proof requested by this step remains incomplete.

| Application | Architecture | Named accepted before | Named accepted after |
| --- | --- | --- | --- |
| Tracee | x86 | 0/2 | 0/2 |
| Tracee | arm64 | 0/2 | 0/2 |

These are named-request counts. Other applications received no work or census.

## Retained instruction and checker evidence

| Requests | P instructions | B refusal | Checker state |
| --- | --- | --- | --- |
| post-Kz5ys3, post-v5OkZx | Read u32 at first argument +88, test `(value | 8) == 10`; read u64 at +168, test nonzero, call bpf_sk_fullsock | B67 | R1 scalar, expected socket type; 65 processed instructions; 128 B stack |
| post-Xpuai5, post-l4q9XW | Same byte offsets and guard, then bpf_sk_fullsock | B106 | R1 scalar, expected socket type; 96 processed instructions; 136 B stack |

The retained target layouts place the actual socket field at physical24.
Physical168 contains scalar mark and inner-header metadata. Public
`__sk_buff.sk` has numeric offset168 in a separate representation.
`kprog/x86/README.md:81-98`, `X86_SIM_ENTRY_SKB` and
`ARM64_SIM_ENTRY_SKB` explicitly select the physical representation.
Substituting the public socket field would require a same-value relation that
this audit does not establish. A nonzero interval and an in-object address do
not supply socket provenance. The design's faithful-interpreter requirement
at `kprog/docs/design.md:104-110` therefore supplies no basis for that change.

## New lifecycle facts

The tracked TLS RX rekey path adds a saved-callback invocation to the proof
boundary. `do_tls_setsockopt_conf` accepts updates only for TLS 1.3
(`net/tls/tls_main.c:661-674`). The hardware RX setup requires TLS 1.2
(`net/tls/tls_device.c:1199-1200`), so a rekey reaches software setup.
Software rekey reuses the RX context and skips parser initialization;
`tls_sw_strparser_arm` is guarded by `!update`. On successful RX rekey,
`tls_finish_key_update` invokes `ctx->saved_data_ready(sk)`
(`net/tls/tls_sw.c:2769-2776`, `:2884-2890`). Callback closure must include
this invocation as well as data-ready delivery. These statements describe
local source control flow, not a concrete admitted execution history.

The direct RX release inventory contains protocol cleanup, device cleanup
and `tls_sw_free_resources_rx`. Protocol cleanup is called by
`tls_sk_proto_close`, under the socket lock. The free-resources wrapper is
called on the hardware RX setup failure path. Both psock drop and TLS RX
release restore their respective saved callbacks under `sk_callback_lock`;
`tls_update` changes saved protocol/write-space state. These bodies identify
local transitions but do not establish every admissible restoration order or
close fresh attachment after an inherited callback.

Header allocation alone also supplies no zero-word invariant.
`tls_strp_load_anchor_with_queue` copies the first `tcp_recv_skb` header.
`__copy_skb_header` copies destination state through `skb_dst_copy` and the
headers group through `memcpy`, including mark and inner-header fields.
`skb_dst_copy` assigns the source `_skb_refdst` and performs destination
reference handling. Whether a particular source header can reach each copy
operation still requires a producer and lifetime proof. No copied-header
history is asserted here.

## Evidence and scope

`evidence.json` retains exact P disassembly, the B refusal excerpt, object and
log paths, original generation and verification commits, artifact digests,
34 source excerpts, and the callback inventory. Eleven inspected kernel
source files match the pinned kernel HEAD
`7647a62dea39f0515785a55c1afd64ba8b1456bf`.
All sixteen retained P/B/context/log hashes match pside22. Four read-only
index lookups retain the original refusal digests. Layouts are retained
pside16 BTF evidence; they were not extracted again.

Production changes, generation and loads: 0. No production landing.
The entry representation is resolved; full guard exclusion, same-byte socket
provenance, callback/header lifetime closure and one concrete admitted history
remain unestablished. This receipt does not classify P as semantically invalid.
Raw evidence and the audit script live at `/workspaces/kprog-raw/pside23/`.

The unchanged worktree was dropped at 2026-12-04T19:21:46Z; saved at
`/workspaces/kprog-raw/worktrees-saved/kprog-pside23-20261204T192146Z`.
