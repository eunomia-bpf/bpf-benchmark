# Tracee processing-limit diagnosis and exit-count candidate

Named Tracee requests: post-LSEu4v (trace_security_task_prctl) and post-g3rXmG (trace_exec_binprm). Retained baseline source: 097e76006ed21e10c3b76f78ca92cbb52e37eb9d, census refresh3 receipt 0eb24c7ea3. Task base: f110b3ad504936b08f11429dd3f3ceabe1edd48f. generation.json records the exact base identity and header diff used during generation; candidate commit a0813d75b4e8d06a27c05acf5e969322f8272225 preserves that header change and its freeze scope.

| Application / cohort | Accepted before | Accepted after | Refused after |
|---|---:|---:|---:|
| Tracee named requests | 0 / 2 | 0 / 2 | 2 / 2 |

The pinned refresh3 application count remains 131 accepted and 34 refused out of 165 Tracee requests. This task adds zero accepted requests and performs no application census.

| Request | B source | Verdict | Refusing B index | Processed | Stack bytes |
|---|---|---|---:|---:|---:|
| post-LSEu4v | 097e76006e | refused, processing limit | 572297 | 16777217 | 512 |
| post-LSEu4v | a0813d75b4 candidate | refused, processing limit | 567589 | 16777217 | 512 |
| post-g3rXmG | 097e76006e | refused, processing limit | 152033 | 16777217 | 416 |
| post-g3rXmG | a0813d75b4 candidate | refused, processing limit | 121666 | 16777217 | 416 |

## Instruction evidence

post-LSEu4v: P initializes EAX at 0x469b, loads an eight-byte word from [RBP+RAX] at 0x469d, stores it to [RDI+RAX] at 0x46a2, increments RAX by eight at 0x46a6, computes ECX=(RAX+8)32 at 0x46aa and compares ECX with ESI at 0x46ad; jbe 0x469d at 0x46af repeats. The baseline B back edge 570276 -> 569622 occurs 115 times in the retained log and maps to generated C line 16666, the native store at 0x46a2. Its repeated invariant tag dispatch carries R1=6. The processed-instruction limit occurs in the following two-byte remainder, P 0x4852 / generated C line 17082. This identifies the eight-byte copying loop and its tag dispatch as the next transformation site; the final instruction alone is a remainder operation.

post-g3rXmG: baseline B151990 calls bpf_iter_num_next and B152022 destroys that iterator. The typed scalar-to-map byte-copy site comes from P 0x31b5, with count RCX=R8-1 from 0x31b1; generated C line 12589 invokes x86_sim_bpf_copy_scalar8_iter. The active iterator state retains variable bounds and loop-carried count/last-byte state alongside map offsets; baseline total_states=1179296 and max_states_per_insn=65. The candidate removes the count update from ordinary iterator steps, sets completed count to the native bound and assigns index+1 only on the existing zero-byte exit. Read/store ordering and the source termination condition are preserved. A 20,474-case exit-count comparison over bounds 0..4095 passed. Candidate total_states=1144786, max_states_per_insn=104; its limit now occurs at B121666, generated C line 8403, the map store corresponding to P 0x215f after the 0x7fff mask at 0x2159. These observations identify source sites and retained states; the bounded log tail does not provide an exhaustive profile of all 16777217 processed instructions.

## Generation and first loads

Worktree kprog-xlimit1 generated the two B with its own gen.py, two workers on CPUs 8-19, virtual memory capped at 6 GiB per process. Generation took 331.7 s for post-LSEu4v and 79.1 s for post-g3rXmG. bsame.py reported different executable sections/relocations for both. vindex claim returned 1 for both; each received one stock-checker load through run_guest.sh in /workspaces/kprog-raw/xlimit1/verdicts. Both add calls returned 0; subsequent read-only lookup reused both refusals. load-identity.json pins the verification-tool base and actual file digests. Request contexts and complete compressed candidate logs are retained here. Source P, checker, kernel and verification tools have zero changes.

Candidate production diff: header +5/-3 lines; freeze scope +1 line. It is saved as candidate.patch and in /workspaces/kprog-raw/worktrees-saved/kprog-xlimit1-20261205T053724Z. The candidate had zero acceptance gains, so wt.sh drop removed the worktree and retained its committed patch. Master received this evidence receipt only.
