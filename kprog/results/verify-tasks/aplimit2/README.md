# arm64 Tracee retained verdicts

All thirteen requests have verdicts for B generated at 744c416db4804c725155c5ecae719a9f1af564fd. This receipt records the completed aplimit1 run, with zero regeneration and zero loads in aplimit2. programs.tsv records source and verification commits, whole-object SHA256, canonical B digest, processed count, retained log, and first refusal. Earlier acensus24 B retained 0 accepted / 13 refused; aplimit1 B retained 8 accepted / 5 refused. Current-session counts remain 8 accepted / 5 refused. Application totals remain with the coordinator census.

The five refusals form two interval-bound cases (post-LZV15h, post-r9Lp3W), two jump-sequence cases (post-djjiwy, post-zxoS6w), and one combined-stack case (post-pG39bL). The interval-bound class ties for largest and is the first source-mapping target. refusals.json retains compact instruction evidence. All original B objects, input and result archives, context records and full logs remain at /workspaces/kprog-raw/aplimit1/.

The eight accepted requests retain their verdicts. The five refused requests remain the continuation scope. No production source was changed by this receipt.


## Completed continuation

The aplimit3 continuation read the completed aplimit2 generation and load outputs. attempts.tsv records four first-load refusals, with source and verification commits, object and canonical B digests, changed-B comparisons, index claim keys, processed counts, and retained logs. Both changed requests remain refused at 9312944414 and 4a71a08a26. No generation, claim, or load was repeated in aplimit3. Both driver.done files say complete, and all four actual loads have durable verdict-index entries. Transfer servers 768098 and 770460 were stopped after checking those records.

source-evidence.json records the five causes and their instruction evidence. post-LZV15h B5183 reads task_info_map at base 52 plus an interval up to 4094, while the value extent is 200 bytes; native P has its byte read at 0xa8c with a 4095-position loop. post-r9Lp3W B9201 reads proc_info_map at base 280 plus an interval up to 4094, while the value extent is 368 bytes; native P has the corresponding read at 0xf88. The lowering retains these source reads. No proved source invariant in this attempt permits narrowing those intervals; their recorded refusals remain.

The bounded-fill candidates retain both jump-sequence refusals. At 4a71a08a26 post-djjiwy reaches B4179 after 2608553 processed instructions, mapped to native P's path-copy backedge at 0xbbc. post-zxoS6w reaches B3361 after 2585992 processed instructions, mapped to the generated path iterator at native label 0xb00. The prior round at 9312944414 processed 5226489 and 5052679 instructions respectively. Every run keeps its verdict with its own B and source commit.

post-pG39bL retains the baseline combined-stack refusal: reported frames 488+40 bytes, rounded combined size 544 bytes against the 512-byte limit. source-evidence.json includes the calls to the existing arm64_sim_bpf_copy_scalar8 helper. No stack load was repeated.

The continuation cohort remains Tracee 8 accepted / 5 refused before and after. All thirteen baseline verdicts remain in programs.tsv. The candidate commits 9312944414, 4a71a08a26, and c25908589c gained zero accepted requests; c25908589c has no generated-B verdict in these rounds. They are saved by wt.sh drop aplimit1 and are not landed. This completes the task's alternative of recording each cause with instruction evidence. Production changes landed: zero.
