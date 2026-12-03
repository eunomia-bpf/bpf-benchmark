# x86 Tracee field-width refusal classification

The two requests in the `access beyond struct (anon) at off 0 size 8` group
are classified as P-side field overreads under the existing physical skb
entry contract. Each retained B represents the same offset and width as P.

| Request | Entry | P PC | B index | Before | After | Processed | Stack |
|---|---|---|---|---|---|---:|---:|
| post-Kz5ys3 | cgroup_skb_ingress | 0x28 | 130 | refused | refused | 117 | 144 |
| post-v5OkZx | cgroup_skb_egress | 0x28 | 130 | refused | refused | 117 | 144 |

Tracee accepted among the named programs: **0/2 before, 0/2 after**;
0 gains and 0 accepted losses. Application-wide counts remain the coordinator
census's responsibility. The retained 1140Z census records Tracee 39/165 and
all applications 183/385; those are that census's numbers.

Both native objects have SHA-256
`5ceec559630627a7cac8cb51cf84f10762af566ac467610d635ade9c90416594`.
At entry PC 0x11, P loads 4 bytes from RDI+88, ORs 8 at 0x19, compares
with 10 at 0x1c and branches away at 0x1f when unequal. At 0x28, bytes
`48 8b bf a8 00 00 00` decode to `mov 0xa8(%rdi),%rdi`: an 8-byte
load from the original entry pointer plus 168. The later null test at 0x2f
follows this memory access. Both request-specific instruction windows are
retained under `/workspaces/kprog-raw/xstruct/`.

B26 calls `bpf_cast_to_kern_ctx`, yielding `trusted_ptr_sk_buff()`; B27
preserves it in r3. B121 loads 4 bytes at offset 88. B123/B127 preserve P's
OR/comparison branch. B128 copies r3, B129 adds 168, and B130 performs
`r1 = *(u64 *)(r1 +0)`. The stock checker reports
`access beyond struct (anon) at off 0 size 8` for each request.

The existing contract in `kprog/x86/x86_sim_local_bpf.h:X86_SIM_ENTRY_SKB`
and `kprog/x86/README.md:81-98` gives P the real kernel skb address. A fresh
layout read of `/workspaces/.agent-state/kprog-ck/build-x86/vmlinux` records
physical `sk_buff.sk` at 24/8 and the anonymous `mark/reserved_tailroom`
union at 168/4. The public `__sk_buff` instead has `family` at 88/4 and `sk`
at 168/8. P uses the public-layout offsets with the physical entry address;
its offset-168 access extends beyond the 4-byte physical union. The source
instruction establishes the width before B generation. `programs.json`
records per-request object and log identities, exact P/B instructions,
generation commit and verification utility commit.

This step records the frozen P and retained checker verdicts. Production
changes: 0 lines; newly generated B: 0; new verifier loads: 0. The B objects
and verification utility are unchanged, so their retained verdicts apply.
The task worktree is dropped and this receipt is committed through the
shared-tree receipt helper. The raw P/B windows, layout excerpts and
verifier summaries are in `/workspaces/kprog-raw/xstruct/`.
