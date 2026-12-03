# Direct context origins through integer offsets

Production commit: 9ed2ffa9d0ab2c8834601bdc4a48ee4fe4560afc. Generated source: 772067c437 plus candidate.patch (9 production lines added, 4 removed). Verification utility: c6db3ef927932077af2c9cbe7b9507c483d222f9. Raw run: /workspaces/kprog-raw/xctx5/. Nine B objects generated, nine canonical comparisons different, nine stock-verifier loads, seven accepted, two refused. All nine were previously refused. The named group has zero accepted-to-refused transitions.

| Application | Assigned accepted before | Assigned accepted after | Prior application census |
|---|---:|---:|---:|
| bcc | 0/1 | 1/1 | 24/25 |
| tracee | 0/13 | 6/13 | 39/165 |

The other five assigned Tracee requests retain their prior verdicts without generation or loading in this step. The seven gains give baseline-plus-task counts bcc 25/25 and tracee 45/165. The retained census counts for cilium 57/64, katran 1/1, otel 12/14 and tetragon 50/116 are unchanged by this task's observations. Baseline-plus-task total: 190/385, from the prior census 183/385. These are the prior census plus the named transitions; the coordinator's next census establishes application-wide counts at master.

The memory-typing pass uses its existing recursive context-offset proof on the direct expression before asking for a tag guard. A constant-one proof tag makes every pointer PHI edge participate; all edges must resolve to the original context at the same displacement. Width-preserving casts and constant integer additions retain the context base. The existing constant-offset load representation also applies to tracepoint sections. P and its signed-address branches stay present. This implements design.md's faithful interpreter specialization submitted to the stock verifier's ordinary safety analysis.

post-AgV8jz: retained B120 is P+0xaa, movzwl (%rax), %eax, after P+0x9d computes ctx+30 and P+0xa1/P+0xa4 test its signed address. Frontend reconstruction from the retained native proof confirmed the shaped IR uses the original ctx with a u16 displacement of 30 and retains the signed branch before B generation. It is now accepted, processed 4784, stack 240.

post-9f2nfr, post-OiT9nK, post-Vbr8q6, post-WzkiRt, post-j33r6k and post-zfqTcT: retained B1501 corresponds to P+0x112, movq (%rcx), %rcx, following ctx+40 and the signed branch at P+0x110. Each is now accepted, processed 12897, stack 144. instruction-evidence.txt records each native proof and the BTF instruction source.

post-hA2pHC remains refused: candidate B20713, modified ctx R3 off=96, processed 7859, stack 392. The P operation is P+0xd41, cmpq $0x0, 0x60(%r15). post-sx7JR4 remains refused: candidate B17304, modified ctx R3 off=112, processed 7293, stack 344. The P operation is P+0xc89, addq 0x70(%r15), %rcx. Their BTF records name CMP_MEM_IMM and ALU_MEM and the inline-assembly memory-load implementation. The current canonical_context_loads collector visits LoadInst. Their B-side representation remains open; this step establishes no P-side cause.

The first guest finished six loads and then stopped during map creation because the invocation omitted INNER. The second guest used the retained real inner-map shapes in /workspaces/kprog-raw/verify-baseline-20261202/inner and only unfinished.tsv's three requests. No completed B was loaded again. Generation and load scripts, both guest logs, all B and proof objects, canonical comparisons and full checker logs remain in the raw run. The verification utility was unchanged at c6db3ef927932077af2c9cbe7b9507c483d222f9. The local compiler build and git diff --check passed. wt.sh land rebased the production commit, pushed master, rebuilt the shared packet-bounds and removed the task worktree.
