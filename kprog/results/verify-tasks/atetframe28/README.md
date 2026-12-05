# arm64 Tetragon remaining-read audit and frame measurements

The task restored the packed tag header from b5c33d8399 and the atetframe27 partial-width recomputation candidate in a worktree based on d48a95b158. Two further candidates were compiled from that worktree. Production changes landed: zero. Tetragon named-cohort acceptance: 0/16 before, 0/16 after. Other applications were outside this task.

| Candidate | Request | Reads recomputed | Stores removed | Whole slots removed | Frame | Instructions |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| atetframe27 retained | post-BZEDvA | 7,225 | 54 | 0 | 680 B | 504,939 |
| atetframe27 retained | post-JJoagQ | 8,059 | 47 | 0 | 680 B | 503,860 |
| Store establishes register/root relation | post-BZEDvA | 7,226 | 54 | 0 | 680 B | 504,940 |
| Store establishes register/root relation | post-JJoagQ | 8,060 | 47 | 0 | 680 B | 503,861 |
| Plus byte liveness for dead stores | post-BZEDvA | 7,226 | 498 | 0 | 680 B | 504,496 |
| Plus byte liveness for dead stores | post-JJoagQ | 8,060 | 487 | 0 | 680 B | 503,419 |

All four compilations returned exit status 0. Each frame rounds to 704 B, above the 512-byte chain budget. No checker load or verdict-index claim was issued. bsame.py reported different for all four candidates against the corresponding retained atetframe27 object; each comparison is retained beside this receipt. Existing verdicts remain with their objects and generating commits.

The first audit completed once and recorded all 355 remaining reads of BZEDvA slots 459/460/461 and all 460 reads of JJoagQ slots 454/455/456. The expanded audit covers the distinct slots in the three copy groups recorded at the earlier live peaks: 21 slots and 21,497 unrecomputed reads for BZEDvA at B138986 (644 live bytes), and 22 slots and 20,832 unrecomputed reads for JJoagQ at B179530 (640 live bytes). It covers those copy groups, rather than every stack slot in the program. Counts and representative instruction locations for each slot are in peak-read-summary.json. Every read location is retained in /workspaces/kprog-raw/atetframe28/peak-read-evidence.json.

Measured instruction evidence: both programs initially save a volatile load from @kprog_unspecified_input into the slot later read at bb.0 line 101 (slot 459 for BZEDvA, slot 454 for JJoagQ). BZEDvA also saves the incoming r1 into slot 461 at entry; JJoagQ saves it into slot 455. These stored values have remaining uses without a usable alternate-root fact. The two tested changes remove individual operations while retaining every complete slot, so frame allocation stays at 680 B. Volatile/escaping slots retain their exclusions.

Seven existing focused cases and three additional cases passed. The additional cases exercise store-created root facts, overwritten low-byte stores, and retained upper bytes across a partial write. The final experimental patch is retained as candidate-full.patch, and was dropped because neither change reduced either frame. The task worktree was removed through wt.sh drop.

Raw outputs are /workspaces/kprog-raw/atetframe28/{measure,measure-bytes,remaining-read-evidence.json,peak-read-evidence.json}. All generation processes were limited to 6 GB; no guest, performance, or timing job ran. All task processes completed.
