# Saved pointer provenance across native copy and fill calls

Candidate `81202ac6b77cfe80614f328f12850e6503ca19da` changes `kprog/formal/c/VerifierLoopShaping.h` by +2/-1 production lines. Each copy/fill byte store already invalidates saved cells that overlap its destination. The candidate keeps untouched cells through the call and retains frame release plus register clobbers. This implements the design.md faithful-interpreter specialization contract. The standard checker and P are unchanged.

The task worktree started at `78330f95e9`. Generation and loads used the candidate and verification utility `c6db3ef927932077af2c9cbe7b9507c483d222f9`. Fourteen requests generated successfully; bsame.py reports every B changed. Fourteen new B were loaded once with recorded inner-map shapes, two workers in one 3 GiB guest. No timing run was performed. Per-request comparisons and verdicts are in `comparison.tsv` and `inventory.tsv`; raw evidence is `/workspaces/kprog-raw/xscalar7/`.

| Application | Named requests | Before accepted | Candidate accepted |
|---|---:|---:|---:|
| tetragon | 14 | 0 | 0 |

All fourteen retained refusals were B21668, scalar store, 5242 processed instructions, stack depth 456. Each candidate is refused at B31217: `R2 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_`; 1143541 processed instructions, stack depth 472. These are the candidate run's own numbers. The request-specific summaries were read before the local checker excerpts.

The first saved-pointer erasure is after P's `0x3fd: call memset`: the previous modeled copy/fill call cleared every saved cell after its stores. The candidate removes that whole-frame clear. The new refusal corresponds to P's `0x1d83: mov rsi,QWORD PTR [rsp+0xd8]`, then `0x1d8b: call bpf_map_lookup_elem`. P previously formed this saved address with `0x16bc: lea rax,[r15+0x10]` and saved it with `0x16c0: mov QWORD PTR [rsp+0xd8],rax`.

The candidate checker state has a zero saved tag at B31182, loads `.bss.kprog_stack+216` as a scalar at B31187, copies it into R2 at B31206 and refuses the call at B31217. `/workspaces/kprog-raw/xscalar7/later-refusal.json` retains nearby BTF source records and the last 32 checker lines for every request. This establishes the new scalar reload; the operation that erased its saved fact remains to be traced. This step does not assign the later refusal a P-side cause.

The candidate had no acceptance gain and was saved with `wt.sh drop xscalar7` in `/workspaces/kprog-raw/worktrees-saved/kprog-xscalar7-20261203T125155Z/`. No production change landed. The named acceptance counts remain 0/14. The source census `20261203T1140Z` remains bcc 24/25, cilium 57/64, katran 1/1, otel 12/14, tetragon 50/116, tracee 39/165; total 183/385. These are retained census counts, not a new census.

Next: start a fresh worktree, apply the saved candidate, and trace the saved `[rsp+0xd8]` fact from P0x16c0 to P0x1d83 using `later-refusal.json`, `trace_slot.py`, the retained proof objects and `kprog/verifier_range_shaping.h`. Determine the exact invalidation and preserve the fact only where the native destination cannot overlap it. Generate each affected B and use bsame.py before its one load. Land only on an acceptance gain. The remaining direct-store target classification from xscalar6 remains pending.
