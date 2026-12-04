# Physical-entry source-interface obligation

The named step records the source-interface obligation for the four Tracee
requests. The stock helper requires socket provenance; the retained same-byte
B reads scalar metadata from the physical skb. A compiler typing change has
no established complete input-domain proof. The four B retain their refusal.

| Application | Architecture | Named requests accepted before | After |
| --- | --- | --- | --- |
| Tracee | x86 | 0/2 | 0/2 |
| Tracee | arm64 | 0/2 | 0/2 |

Production changes: 0. New generations: 0. New loads: 0. Application-wide
counts remain with the coordinator's census. The two earlier public-context
x86 acceptances remain attached to their own B and source commits.

## Instruction and checker evidence

The source used by the retained B is 546f11a2606df9668d100723e8162be6c2b94dba.
Its verification source is 508fd438b146880fc4b7de0b44b8087745cb7257.
The inspected kernel is 7647a62dea39f0515785a55c1afd64ba8b1456bf.
evidence.json records this audit's worktree base and shared HEAD, source
hashes with line-numbered excerpts, both target layouts, all four P entry
sequences, exact B refusal excerpts, and read-only verdict-index lookups.
All four P, B, context and log SHA-256 sets matched the predecessor receipt
during this session. Each lookup returned the retained refusal.

For x86 post-Kz5ys3 and post-v5OkZx, P reads u32 at entry+0x58 at instruction
0x11, ORs with 8, compares with 10, reads u64 at entry+0xa8 at 0x28, checks
nonzero, and calls bpf_sk_fullsock through relocation 0x39. B reads the
same physical eight bytes through bpf_probe_read_kernel, obtains
R1=scalar(umin=1), and is refused at B67.

For arm64 post-Xpuai5 and post-l4q9XW, P starts with
ldr w8,[x0,#0x58], orr w8,w8,#8, cmp w8,#10, then
ldr x0,[x0,#0xa8] at 0x28, cbz x0,... at 0x2c and the helper relocation
at 0x30. B is refused at B106 with R1=scalar(umin=1).
All four checker messages require sock_common, sock, tcp_sock or xdp_sock
where the argument is scalar.

## Admitted-entry contract

Let a=load_u32(ctx+88) and w=load_u64(ctx+168). P's helper path needs
a in {2,10} and w nonzero. The OR comparison preserves every bit except
bit3, so this statement concerns the complete 32-bit load.

The native entry ABI supplies physical struct sk_buff
(kprog/x86/README.md:81-100). Both retained BTF layouts place sk at24,
the _skb_refdst/_sk_redir union at88, and mark/reserved_tailroom at168,
inner_protocol/inner_ipproto at172 and inner_transport_header at174.
The public __sk_buff layout instead places family at88 and sk at168.
Those field names refer to different address expressions.

net/core/filter.c:9957-9966 converts public family to a load through
physical sk, and :10098-10102 converts public sk to physical24.
This documents the public interface; replacing P's physical168 read with
physical24 would change its memory access.

A same-byte typing fact needs an admitted-entry relation that says w has
socket provenance whenever the guard holds. A branch-elimination fact
needs a proof that the guard never holds over the complete admitted domain.
The field declarations and nonzero comparison establish neither relation.

## Producer, prior-program and reinjection coverage

All source paths below are in vendor/linux-framework and have their exact
ranges and file hashes retained in evidence.json.

| Boundary | Established source fact | Obligation remaining |
| --- | --- | --- |
| Cgroup ingress | net/core/filter.c:134-170 invokes the cgroup hook before its later socket filter. include/linux/bpf-cgroup.h:190-214 checks the supplied socket. | The checked socket is the word at physical24; its family check establishes no predicate on physical88. |
| Cgroup egress | net/ipv4/ip_output.c:318-350 and net/ipv6/ip6_output.c:211-223 pass the existing skb to the cgroup wrapper. | Complete histories of that skb need an invariant on the union at88. |
| Common cgroup entry | kernel/bpf/cgroup.c:1561-1624 installs skb->sk and computes packet context pointers, then runs the effective program array. | Entry supplies no socket relation for the scalar bytes168..175. |
| Earlier attached programs | kernel/bpf/cgroup.c:62-93 passes the same ctx to successive programs. net/core/filter.c:8871-8913 permits mark writes; :9813-9822 maps them to the physical scalar mark. | Any predicate involving w needs preservation across allowed earlier programs; a fresh-allocation-only fact is insufficient. |
| Ordinary destination state | include/linux/skbuff.h:1144-1247 stores destination references with the NOREF bit and copies that state; net/core/skbuff.c:1558-1571 copies skb destination state. | Destination-state reasoning covers only that union interpretation and needs its own lifetime invariant. |
| Socket-message redirection | include/linux/skmsg.h:588-638 reuses the union for a socket with ingress and strparser flags. net/core/skmsg.c:1108-1136 clears redirection before running stream_verdict and sets strparser afterwards. | A blanket low-bit argument for destination pointers does not cover all union interpretations. The setter alone establishes no cgroup reachability. |
| Dequeue, retry and ingress | net/core/skmsg.c:695-735 clears redirection before handling queued data, with state restoration on retry; :647-656 splits socket send from ingress; :544-585 queues a sk_msg. | These particular paths establish ordering, not a complete exclusion over all re-entry histories. |
| Retained test-run path | net/core/skbuff.c:311-326 clears the allocated header; net/bpf/test_run.c:875-952 admits and copies public test fields; :1056-1073 installs the socket; :1144-1159 calls the program. | Its zero word at88 establishes an early-return path on this domain only. |

The source-interface obligation is now explicit: either supply a complete
guard-exclusion invariant closed under all those histories, or provide the
physical-entry relation that establishes socket provenance at the same bytes.
The current evidence establishes local path facts and the ABI mismatch.
It establishes no complete global unreachability proof and no concrete
admitted-entry counterexample. The refusals remain the checker observations
for the retained B; whole-P semantic classification stays open.

## Delivery and next step

The task made no production change and generated no candidate B, so there
is no new B for bsame.py, index claim/add, or a first load. Retained artifact
hashes, read-only index lookups and the four log summaries were checked.
The task worktree is dropped after inspection. Receipt files are committed
through the shared-tree receipt helper.

result.md identifies the next source-contract work and the exact files
to start from. No background jobs were started.
