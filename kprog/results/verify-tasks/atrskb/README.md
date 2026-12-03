# arm64 Tracee SKB structure accesses

Inspection at `ffbb5e90d4e54ed7c13395bc8c5909494592c578` records the task's
P-side completion condition for both named Tracee programs.

| Program | Post | Before | After |
|---|---|---|---|
| cgroup_skb_egress | post-Xpuai5 | refused | refused |
| cgroup_skb_ingress | post-l4q9XW | refused | refused |

Named Tracee accepted count: 0/2 to 0/2. Full-application counts are provided
by the coordinator's master census. This inspection generated zero B objects,
performed zero verifier loads, and changed zero production lines. The verdicts
are retained baseline records, with per-program verification-tool identities
in `evidence.json` (`8991e944c9c63730bac0b60e84d43ad8ffc7a415`).

Both native entries read 4 bytes at entry offset 88, then 8 bytes at entry
offset 168: egress PC `0x172e78`, ingress PC `0x171af8`, instruction
`f9405400` (`ldr x0, [x0, #0xa8]`). Their baseline B instruction 79 reads
`*(u64 *)(r0 +168)` from `trusted_ptr_sk_buff()` and the stock checker reports
`access beyond struct (anon) at off 0 size 8`.

The arm64 kernel BTF identifies physical `sk_buff + 168` as the 4-byte
`mark`/`reserved_tailroom` union; its `sk` pointer is at offset 24. Public
`__sk_buff` uses offset 88 for `family` and offset 168 for `sk`. The native
entry contract supplies the kernel context (`kprog/README.md:68`);
`ARM64_SIM_ENTRY_SKB` retains that identity through `bpf_cast_to_kern_ctx`
(`kprog/arm64/arm64_sim_local_bpf.h:383-393`). The generated load preserves
P's offset and width. The stock public-context conversion translates
`__sk_buff.sk` to physical `sk_buff.sk`
(`vendor/linux-framework/net/core/filter.c:10098-10101`). Substituting that
public field would change the memory access modeled from P.

The task freezes P; the arm64 performance freeze is recorded in
`kprog/docs/user-instruction.md:511`. Both entries retain their P-side layout
classification and their recorded refusals. Further work requires authorization
to correct P's entry layout or its native ABI. Raw inspection, native disassembly,
BTF extraction, and checker excerpts remain under `/workspaces/kprog-raw/atrskb/`.
The task worktree is dropped and this receipt is committed with the prescribed
private-index helper.
