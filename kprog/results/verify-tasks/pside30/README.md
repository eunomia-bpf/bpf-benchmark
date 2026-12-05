# Parser transition, release and target kfunc evidence

The four named Tracee requests retain their original refusal. This session
records additional source and executable evidence for the open effect closure.
The fifteen producer families remain 6 proved, 9 open, 0 failing. The requested
advance of a whole family remains unfinished at the session boundary.

| Application | Architecture | Accepted before | Accepted after |
| --- | --- | --- | --- |
| Tracee | x86 | 0/2 | 0/2 |
| Tracee | arm64 | 0/2 | 0/2 |

Production changes, generations and loads: 0. Other applications received no
work or census. All sixteen retained P/B/context/log digests match pside29. Four read-only
verdict-index lookups also return refusal.
Generation source remains 546f11a2606df9668d100723e8162be6c2b94dba;
verification source remains 508fd438b146880fc4b7de0b44b8087745cb7257.

## Direct transition order

The sole parser-bit setter follows the stream verdict in skmsg.c:1129.
In the PASS continuation, skmsg.c:1045 sets ingress bit0 before ingress
mapping, linearization and publication of msg->skb. The resulting u32 is odd.
DROP clears the word at :1083 before tcp_eat_skb and sock_drop.

For REDIRECT, tcp_eat_skb returns immediately on the parser bit
(net/ipv4/tcp_bpf.c:20-24). Its later receive cleanup is therefore absent
from this direct pre-transition interval. Successful redirection queues the
head at skmsg.c:989. The worker clears the word at :712 before the handler;
teardown clears at :837 before dropping it. Error paths in the redirect
routine also clear before dropping. The fragment-release chain examined in
pside29 is reached through the later linearization path, after the PASS OR.
These local orders leave independent aliases and later writes as separate
obligations.

## Header and release effects

__skb_clone sets sk=NULL, destructor=NULL and users=1 for the new header
(skbuff.c:1611-1642). alloc_skb_for_msg allocates a separate wrapper and sets
its destructor to NULL (:1648-1667). The parser detaches skb_head before its
receive callback (strparser.c:294-301). The global skb_nextp spelling
inventory resolves to the parser source and its structure declaration.
A new-head iteration resets skb_nextp at :183-185 before the append
write at :203. This closes that direct stale-interior-field route; it does
not establish the entire pre-setter escape invariant.

skb_release_head_state first drops the destination and then dispatches the
destructor (skbuff.c:1175-1195). INDIRECT_CALL_4 retains an indirect fallback
(indirect_call_wrapper.h:17-38); its four shortcuts are not an exhaustive
callback inventory. Both target BTFs identify 13 built-in sk_buff-parameter
functions among the network destructor spelling candidates. All 13 source
bodies, source hashes and line spans are retained and ordered by body length.

The accounting-only sock_ofree and sock_rmem_free bodies update socket
counters and contain no header write or external callback. The other bodies
reach socket lifetime, write-space, queue/work, completion or file effects.
For example sock_wfree calls sk_write_space at sock.c:2693 and tcp_wfree
queues socket work at tcp_output.c:1411-1418. Indirect/copy assignments and
module-origin callbacks still need their actual header-origin argument.
The 13 functions are a typed candidate inventory, not an exhaustive set of
admitted destructors.

## Executable kfunc surface

The retained named x86 and arm64 vmlinux hashes match pside29. Their BTF and
set8 sections yield all function IDs, flags and parameter types. The arm64
BTF hash also matches the inherited retained-target BTF hash. These checks
bind the named executable evidence; they add no assertion about full old
guest-image identity.

The registration-to-hook map is joined to actual target set membership:

| Built-in candidate surface | x86 functions / sets | arm64 functions / sets |
| --- | --- | --- |
| Common plus cgroup hook | 133 / 9 | 133 / 9 |
| Common plus tracing hook | 214 / 15 | 214 / 15 |
| Common plus SK_SKB hook | 97 / 6 | 97 / 6 |

Cgroup socket-address and socket-ops registrations share the cgroup hook;
counting only registrations spelled CGROUP_SKB would miss those sets.
Tracing has four source hook filters and an fsverity set absent from the
named vmlinux. The figures are candidate supersets, not measurements of
runtime call admission. Hook filters, argument checks, initialization and
external module bindings still require composition. For a non-LSM, non-session,
non-iterator trace callback, the three present source filters exclude seven
filesystem, two session and one socket-iterator members, reducing the built-in
candidate superset from 214 to 204. This still supplies no full effect proof.
Module emit and arm64
narrow-memory source effects are retained separately with source hashes.

## P and B evidence and continuation

P reads u32 at physical88, tests (value | 8) == 10, reads nonzero u64 at
physical168, then calls bpf_sk_fullsock. Target sk is physical24;
physical168 contains mark/reserved_tailroom and inner-header scalar fields.
The faithful-memory contract remains design.md:104-110.

| Requests | Retained B refusal | Checker state | Processed instructions |
| --- | --- | --- | --- |
| post-Kz5ys3, post-v5OkZx | B67 | R1 scalar; socket type expected | 65 each |
| post-Xpuai5, post-l4q9XW | B106 | R1 scalar; socket type expected | 96 each |

No concrete admitted cgroup history or complete exclusion proof was
established. The source facts support retaining the existing scalar type.
Every open family carries its current missing fact in evidence.json.
The exact next step and raw evidence paths are in result.md.
