# Socket-clone and reverse ULP lifetime audit

The four named Tracee requests retain their recorded stock-checker refusals.
This step established initial clone state and the named TLS receive/ULP
transitions. The complete admitted-entry proof remains incomplete. No
compiler fact was introduced, and no B was generated or loaded.

| Application | Architecture | Named accepted before | Named accepted after |
| --- | --- | --- | --- |
| Tracee | x86 | 0/2 | 0/2 |
| Tracee | arm64 | 0/2 | 0/2 |

Other applications received no work or census. These are named-request counts.

## Retained program and checker evidence

Generation source: 546f11a2606df9668d100723e8162be6c2b94dba.
Verification source: 508fd438b146880fc4b7de0b44b8087745cb7257.
Kernel source: 7647a62dea39f0515785a55c1afd64ba8b1456bf.
All sixteen P/B/context/log hashes match pside19. Four read-only verdict-index
lookups retain refusal. The exact P disassembly, B refusal excerpts, artifact
paths and digests are recorded per request in evidence.json.

| Requests | Refusing B instruction | Checker state | Processed | Stack |
| --- | --- | --- | --- | --- |
| post-Kz5ys3, post-v5OkZx | 67: call bpf_sk_fullsock | R1 scalar, expected socket type | 65 | 128 B |
| post-Xpuai5, post-l4q9XW | 106: call bpf_sk_fullsock | R1 scalar, expected socket type | 96 | 136 B |

P's helper-reaching guard reads physical88 and tests membership in {2,10};
it then loads the nonzero word at physical168 and passes that same word to
bpf_sk_fullsock. At these target layouts, physical168 includes scalar mark
and inner-header metadata. The actual socket field is at physical24.
The local lifetime findings below do not establish a new global entry fact.

## Initial clone state and subsequent attachment

sock_copy copies sk_data_ready and sk_user_data. sk_clone initializes fresh
receive/write/error queue heads, clears backlog and send_head, and clears
NOCOPY user_data. sk_psock_init installs NOCOPY|PSOCK. Consequently the
initial clone has no parent psock through sk_user_data. tcp_bpf_clone restores
the named protocol-array case and leaves sk_data_ready unchanged.

Before a fresh attachment, inherited sk_psock_strp_data_ready has no psock
and performs no parser call. The inherited verdict callback can invoke
read_skb; its actor sk_psock_verdict_recv checks psock and drops the skb when
absent. This distinguishes callback inheritance from parent queue inheritance.

A later sock_map_link allocates and initializes new psock state and saves
the callback currently installed on the child. That saved callback must be
followed as stored; it cannot be assumed to equal the parent's original
saved callback. This subsequent lifetime remains in the global obligation.

## Reverse TLS and receive boundaries

The reverse-order setters have no symmetric psock exclusion. tls_init
requires ESTABLISHED and stores the current protocol; TLS RX arm saves the
current data_ready and installs tls_data_ready. When TLS RX exists, the
psock stream-parser callback delegates to psock.saved_data_ready.

The named receive boundaries are now pinned:

- tls_sw_read_sock returns -EINVAL when sk_psock_get succeeds.
- tls_sw_recvmsg consumes psock messages through sk_msg_recvmsg; that reader
  copies scatterlist payload pages to the supplied iterator.
- Its decrypted-record path calls sk_psock_tls_strp_read, which drops the
  destination, clears physical88, invokes the stream verdict and clears
  skb.sk. This adapter does not set the strparser flag.
- A redirect uses sk_psock_skb_redirect. The queue worker clears physical88
  before the send path and overwrites retry redirection without the parser bit.

TLS header copies and retained anchors remain relevant: the parser copies
headers from tcp_recv_skb, and its hold path transfers or clones headers.
A distinct header therefore supplies no zero-mark or pointer-provenance fact.

psock drop restores its protocol, clears user_data and restores its saved
callback under the callback lock. TLS RX release restores its own saved
callback under that lock. Protocol restoration with an existing ULP uses
tcp_update_ulp/tls_update. These named operations do not by themselves close
all overlapping install/remove histories and retained header aliases.

## Other installation boundaries

The tracked in-tree ULP registration inventory names TLS, MPTCP and
ESP-in-TCP. ESP-in-TCP rejects existing sk_user_data. MPTCP initialization
requires sk_kern_sock and has a clone callback. TLS has no clone callback;
the common setter rejects non-cloning ULP installation on a listener.
The OVPN TCP header-copy caller rejects existing sk_user_data and requires
ESTABLISHED at attachment. These are source transition facts. They do not
exclude kernel sockets from the admitted domain or establish an external
module inventory.

## Remaining proof and result

54 pinned excerpts across 15 source files, seven findings and the ULP
registration inventory are retained in evidence.json and the raw directory.
Neither a complete guard-exclusion proof nor same-byte socket provenance
has been established. No concrete admitted history satisfying both guard
conditions was established. The four original refusals remain with their B
and source commits; this audit does not classify P as semantically invalid.

Production changes: 0. Generations: 0. Loads: 0. Background jobs: 0.
The inspection worktree was dropped. result.md records the exact next step.
Raw evidence: /workspaces/kprog-raw/pside20/.
