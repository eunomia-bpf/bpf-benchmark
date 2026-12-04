# Public cgroup skb context and byte-range representation

The public entry context is `__sk_buff`. For Tracee, native offset 88 is
`family` and offset 168 is its 8-byte `sk` pointer. The ordinary compiled
objects use these same public offsets. Modeling them with the physical
kernel `sk_buff` layout caused the earlier struct refusal.

The native IPv4 byte guards test the high nibble and compare the even-masked
low nibble against six before shifting the byte. The shaping pass preserves
these guards as equivalent scalar intervals and preserves each architectural
register result. AArch64 keeps the complete byte guard through UBFIZ and its
32-bit arithmetic. Each instruction sequence has no intervening incoming
branch. The x86 shift's flags are dead; AArch64 comparison flags are retained.

| Architecture | Application | Requests | Accepted before | Accepted after |
|---|---|---|---:|---:|
| x86 | Tracee | post-Kz5ys3, post-v5OkZx | 0/2 | 2/2 |
| arm64 | Tracee | post-Xpuai5, post-l4q9XW | 0/2 | 2/2 |
| x86 | Cilium | post-7bhy3x, post-JQno3I, post-lDNzGx | 3/3 | 3/3 |

These are this task's request counts. Application census totals remain in
the coordinator's census.

The accepted x86 Tracee B processed 14,544 instructions, stack 160 bytes.
The accepted arm64 Tracee B processed 17,407 instructions, stack 136 bytes.
The retained Cilium verdicts remain accepted after generation and one load
of each different B. No accepted request in these cohorts was lost.

Raw records: `/workspaces/kprog-raw/pside/`. `masked5-comparison.json`,
`armhigh2-comparison.json` and `accepted-comparison-corrected.json` record
canonical object comparisons. `masked5-verdicts/`, `armhigh2-verdicts/` and
`accepted-verdicts/` retain checker output and request context. The shared
verdict index records the actual arm64 loads on spark-9773. The verification
tool source is commit `508fd438b146880fc4b7de0b44b8087745cb7257`.

The boundary checks cover 56,064 x86 branch/result cases, 262,144 AArch64
bitfield-result cases, all 256 byte values for the combined AArch64 guards,
and rejected matching when registers, masks, thresholds, incoming branches
or observed x86 flags differ. Raw check results are `range-checks.txt` and
`high-range-checks.txt`.

Other prior P-side records remain under active audit. `audit-x86.json` and
`audit-arm64.json` distinguish a refusal at a recovered source read, a private
B frame or analysis limit, and a missing full native input/path witness.
Those records are intermediate evidence, not final unsafe-P classifications.
