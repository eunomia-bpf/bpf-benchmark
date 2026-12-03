# Scalar refusal mapping and native division faults

The 68 selected requests comprise 26 later scalar-memory refusals from the xexload3 receipt and 42 separate operations from the original scalar inventory. The first view was vlog.py on each retained log. programs.tsv records the refusing B index, processed instructions, native instruction, source and verification-tool commit, hashes and the next step for every request. Raw summaries, 32-line checker windows and historical generated-source windows remain in /workspaces/kprog-raw/xscalar2/. Historical generation renders only C from retained proof objects; it performs no B generation or checker load.

All 26 later sites are mapped: 18 native stores, six memory CMP/TEST operations, and two 71-byte memcpy calls (post-LYc4yz and post-XxEgoz). None maps to a MOV-family memory-to-GPR read missed by the recovery matcher at the refusing instruction. Address provenance remains to be diagnosed; a scalar store in B alone does not establish that P writes kernel memory.

Six earlier DIV sites reach the existing native architectural-fault representation. In B it is `r0 = 0; *(u64 *)(r0 + 0) = r0; exit`, and the checker refuses that store. The actual P operations are register divisions, rather than scalar-pointer arithmetic or scalar memory operations. kprog/x86/x86_sim_local_bpf.h:3194-3214 represents architectural faults, and its unsigned DIV arms at lines 3816-3825 select the fault when the divisor is zero or the quotient cannot fit. This is the existing design.md Boundary Rules requirement to represent native fault behavior faithfully.

| Application | Request | P offset | P instruction | Refusing B | Processed | Retained branch |
|---|---|---|---|---|---:|---|
| cilium | post-PuYq2a | 0x946 | div    ecx | B27938 | 5789 | divisor register equals zero before fault arm |
| cilium | post-a8QccF | 0x946 | div    ecx | B27938 | 5789 | divisor register equals zero before fault arm |
| cilium | post-e5xyPj | 0xdcd | div    ecx | B27538 | 1377 | divisor register equals zero before fault arm |
| cilium | post-jh6Quu | 0x946 | div    ecx | B27938 | 5789 | divisor register equals zero before fault arm |
| cilium | post-m1VTfF | 0xdcd | div    ecx | B27538 | 1377 | divisor register equals zero before fault arm |
| otel | post-Odott1 | 0xa95 | div    rsi | B16498 | 4020 | divisor register equals zero before fault arm |

For post-PuYq2a, post-a8QccF and post-jh6Quu, P checks WORD [r13+4] at 0x929, calls bpf_get_prandom_u32 at 0x93a, reloads that field into ECX at 0x93f and divides at 0x946. The retained B proves the first read nonzero; the second read has range 0..65535 and takes the zero branch at B27936. For post-e5xyPj and post-m1VTfF, P reloads WORD [r15+4] at 0xdc6 and divides at 0xdcd; the retained zero branch is B27536. These loads address mutable cilium_lb4_serv map values. The field's earlier nonzero observation does not establish a nonzero value for its later load.

For post-Odott1, P loads a byte from [r15+0x23] into ESI at 0xa81 and executes DIV RSI at 0xa95. Retained B16489 reads ruby_procs offset 35, B16495 takes the large-dividend path, and B16496 reaches the zero-divisor branch with R4=0. These six requests retain the P-side zero-divisor proof obligation and stay declined with P frozen. division-evidence.txt contains the native disassembly and each checker branch and register state. No generator change is justified by these six division sites.

| Application | Selected | Before accepted/refused | Retained after accepted/refused | P-side DIV diagnoses | Pending diagnoses | New loads |
|---|---:|---|---|---:|---:|---:|
| cilium | 17 | 0/17 | 0/17 | 5 | 12 | 0 |
| otel | 2 | 0/2 | 0/2 | 1 | 1 | 0 |
| tracee | 49 | 0/49 | 0/49 | 0 | 49 | 0 |

Counts describe retained verdicts for these named requests, with zero new B generations and zero new checker loads. Application-wide counts belong to the coordinator census. Verification-tool identities for the retained loads are listed per request and in source-identity.json. This session changes only receipts. The next session continues the 62 pending diagnoses, starting with post-7bhy3x's recovered stack load and memory TEST at 0x11c1/B2892, then the shared Cilium store sites. The two memcpy fault arms also require a separate cause check.
