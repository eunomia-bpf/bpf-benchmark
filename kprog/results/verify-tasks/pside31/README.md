# Parser callback admission consistency

The named four Tracee requests retain their recorded refusal. The 88-parser
family remains open: the inherited intended-function inventory does not yet
establish its arm64 callback-admission premise. This receipt records a concrete
artifact consistency blocker and preserves the existing verdicts.

| Application | Architecture | Accepted before | Accepted after |
| --- | --- | --- | --- |
| Tracee | x86 | 0/2 | 0/2 |
| Tracee | arm64 | 0/2 | 0/2 |

Producer families: 6 proved, 9 open, 0 failing. Whole-family status changes: 0.
Production changes, B generations and program loads: 0. Other applications
received no work. All sixteen retained P/B/context/log digests match pside30.
Generation source remains 546f11a2606df9668d100723e8162be6c2b94dba;
verification source remains 508fd438b146880fc4b7de0b44b8087745cb7257.

## Header origin and callback boundary

strparser.c:171 allocates a separate header through skb_clone. The parser owns
it through skb_head (:182-185), exposes it to parse_msg (:213), and detaches
skb_head before rcv_msg (:296-301). The receive callback runs stream_verdict
before setting the parser bit (skmsg.c:1123-1129). Thus any complete exclusion
argument must compose the parse/verdict and observation callbacks with the
same-header ownership argument. The local clone, detach and transition facts
alone do not classify every independent reference. No concrete admitted
failing history is asserted in this receipt.

## Retained arm64 set8 and BTF disagreement

An independent raw-BTF decoder reaches both targets' declared type-section
ends. Reading the selected set8 records directly from ELF symbols reproduces
the inherited numeric membership. Both vmlinux and BTF hashes match pside30.
The arm64 BTF bytes also match the separately retained
verify-arm64-20261202/inputs/arm64-kernel-btf.bin.

| Source-declared member | arm64 set8 ID | Name decoded at that ID | ID of declared name in the same BTF |
| --- | --- | --- | --- |
| bpf_dynptr_from_skb | 69311 | bpf_dynptr_set_rdonly | 69300 |
| bpf_dynptr_from_skb_meta | 69312 | bpf_dynptr_size | 69301 |
| bpf_arena_alloc_pages | 69065 | bpf_array_map_seq_next | 69054 |
| bpf_arena_free_pages | 69067 | bpf_array_map_seq_start | 69056 |
| bpf_arena_reserve_pages | 69071 | bpf_async_cb_rcu_tasks_trace_free | 69060 |

The declarations are filter.c:12443-12449 and arena.c:914-920; registration
references appear at filter.c:12467-12482. The source windows match kernel
7647a62dea39f0515785a55c1afd64ba8b1456bf. The corresponding selected x86 sets
resolve to their declared names. Named arm64 __BTF_ID__func symbols separately
include multiple stored IDs for bpf_dynptr_from_skb; the exact symbol names,
values and decoded names are retained in evidence.json. No cause for the
artifact discrepancy or assertion about a running guest is inferred here.

Consequently the earlier 133/214/97 candidate counts retain their recorded
artifact scope; their intended source-function interpretation is not a
complete arm64 admission proof. No program acceptance is changed by this
finding. A canonical retained guest executable/table binding is needed before
these numeric sets can close the callback obligation.

## Retained P and B

P reads u32 at physical88, tests (value | 8) == 10, and passes the nonzero u64
at physical168 to bpf_sk_fullsock. The target socket field is physical24;
physical168 holds scalar metadata. Retained B reads the same physical168
bytes and reaches the helper with R1 scalar. x86 refuses at B67 after 65
processed instructions; arm64 at B106 after 96. Full retained disassembly,
refusal excerpts, source identity and object/log hashes are in evidence.json.
The design.md:104-110 faithful-memory contract remains the lowering boundary.
The next step is in result.md. Raw audit: /workspaces/kprog-raw/pside31/.
