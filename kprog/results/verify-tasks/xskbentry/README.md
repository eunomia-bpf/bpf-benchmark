# SKB entry and BCC context instruction correspondence

Inspection source: `e9d0bfd40b5b840144b41f04541f06d8fba139a6`.
This task records the P-side completion condition for the three named programs.
`evidence.json` contains independently checked native SHA-256 identities,
current disassembly windows, retained checker instructions, run identities,
and the original full-log paths and hashes.

| Application | Program | Before | After |
|---|---|---|---|
| Tracee | cgroup_skb_ingress | refused | refused |
| Tracee | cgroup_skb_egress | refused | refused |
| BCC | inet_sock_set_state | refused | refused |

Named-program accepted counts: Tracee 0/2 to 0/2; BCC 0/1 to 0/1.
These are retained per-program verdicts. This task generated zero B objects
and performed zero verifier loads. It changes zero production lines.
The inspection used `kprog/verify` source at
`90eb95b995f2dd20e4f33995d7b83b62bc32ca9f`; the baseline loads identify their
verification tool as `5645855f3c`. Full-application counts remain with the
coordinator's census and its generator commits.

For both SKB programs, native PC `0x11` reads 4 bytes at entry offset 88,
and PC `0x28` reads 8 bytes at offset 168. The documented native entry
contract supplies the actual kernel `sk_buff` address through
`bpf_cast_to_kern_ctx`. Physical offset 88 is `_skb_refdst`; physical offset
168 is the 4-byte `mark`/`reserved_tailroom` union. The physical `sk` pointer
is at offset 24. The public `__sk_buff` offsets 88 (`family`) and 168 (`sk`)
belong to a different layout. The stock public-context conversion in
`net/core/filter.c:10098-10101` explicitly translates its `sk` field to the
physical `sk` offset. Substituting that public field for P's physical
8-byte offset-168 access changes the modeled memory read. Both programs
therefore retain their P-side entry-layout classification.

For BCC, metadata records tracepoint `prog_type=5`. Native PC `0x2dd` reads
context+8; PC `0x41e` reloads that value; PC `0x422` adds `0x710`; and
PC `0x42e` performs `mov rsi,QWORD PTR [rsi]` after a sign-bit test.
The retained context-displacement trial at source
`0a3b609dfd6f50eb13d116a839fb572bb26728e2` plus its recorded patch reaches
B instruction `571: (79) r1 = *(u64 *)(r0 +0)` and reports
`R0 invalid mem access 'scalar'`. Its full checker log and B identity are
recorded in `evidence.json`. Stock `tp_prog_is_valid_access` permits aligned
tracepoint-context reads and supplies no pointer type for that loaded value
(`kernel/trace/bpf_trace.c:1455-1473`). A sign-bit test establishes no readable
object bounds. This is P's raw dereference after context displacement has
been represented, so the recorded refusal remains P-side.

The x86 P freeze is recorded in `kprog/docs/user-instruction.md:401-402,449`.
Next work on these entries requires a P-side layout/access correction or an
explicitly authorized native entry-ABI change. The task worktree was dropped
without production edits; this receipt is committed through the prescribed
private-index helper. Raw inspection records live under
`/workspaces/kprog-raw/xskbentry/`.
