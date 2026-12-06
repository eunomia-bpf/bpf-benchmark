Tracee post-LSEu4v: 0/1 accepted before and 0/1 accepted after this collection. The recorded x86 census baseline remains 299/385. Full application totals belong to the census.

B at f47f805798 retains its indexed refusal: 16,777,217 processed instructions, stopping at B202006 / P0x28a7; caller frame 504 B, rounded chain 512 B. No compiler candidate was generated, compared, claimed or given a new indexed verdict. No production change landed.

The xlsframe98 rotating text buffer contains 578,978 instruction records at 25,230 instruction indices in 1,073,741,823 bytes. Its sampled leader was B346854/P0x74d6 with 539 visits. It contains zero instruction records for B570592. The buffer includes the final processing-limit report; it does not contain the whole chronological trace.

This task recovered the missing collection with an array of 1,048,576 counters at the existing checker's do_check loop. The probe reads the instruction index through r13 and counts while the current process name is verify-b. The stock kernel image, request B, maps, and verification driver are retained. No kernel, module, loader or checker source changed. The initial attachment at offset 0xae returned EILSEQ before the request ran. Inspection of the running kernel's instruction bytes established offset 0x9e. The corrected collection completed with exit 0 and 60,256 visited instruction indices.

The aggregate contains 16,777,221 visits, four more than the request's reported processing count. These four aggregate visits remain unassigned; complete-counter-summary.json records the counter domain and conservative per-site bounds. The largest sites are separated by more than four visits.

| BTF site | Native P | Peak aggregate visits | Aggregate visits at source site |
| --- | --- | ---: | ---: |
| B570592 | 0x3a04, compare r13 with 0x6cfb | 24,606 | 24,666 |
| B194853 | 0x349a, load r13 from rsp+8 | 18,478 | 65,302 |
| B346854 | 0x74d6, load rax from rsp | 15,747 | 104,979 |
| B569257 | 0x41bd, byte load in copy tail | 12,300 | 184,470 |
| B569041 | 0x4bd5, four-byte store in copy tail | 12,300 | 46,158 |

B570592 is a 32-bit load from fp-264. B194853 and B346854 begin scalar-payload accesses at map value offset 424. The native copy region has the eight-byte loop at P0x418e..0x419f and the four-, two- and one-byte tails at P0x4bd0, P0x4be5 and P0x41bd. Counters establish repeated visits at these sites; they do not establish one site as the sole cause of the final processing limit.

The BTF/native mapper reconstructs the saved lowering chain on current master and records the basis of each mapping. The five table entries match both generated line and source text. The full map resolves 18,672 of 23,947 BTF source records; unresolved records remain explicit. The previous text sample, full aggregate counters, map, native regions, collector source, image identity and worker output are retained. vlog.py reports refused, B202006, processed=16777217, stack=504 for the logging-only run. Its output is a diagnostic alongside the original indexed refusal.

The saved chain was restored as f5f21e9b44 and 841e8b2e09 solely to reconstruct mappings. Those are unlanded restorations of 73e8f7449c and f47f805798, not a new lowering candidate. The task worktree is saved and removed with wt.sh drop.

Exact next step: use complete-counts.tsv.gz, complete-counter-summary.json, btf-native-map.json.gz and native-regions.json to address the measured fp-264 comparison, scalar-payload spill reads, and copy-tail paths together in one faithful lowering candidate. Start from current master plus saved 73e8f7449c and f47f805798. Preserve native memory order, faults, value intervals and the rounded chain <=512 B. Generate only still-refused post-LSEu4v, compare with retained B using bsame.py, claim and load each changed unindexed B once, then land only a named-request gain. Do not repeat this collection or an indexed load of the retained B.

Background: none. Collection PID 332206 and preflight have exited. No server was started. The measured-site endpoint is complete; the compiler reduction and its acceptance verdict remain the next step.
