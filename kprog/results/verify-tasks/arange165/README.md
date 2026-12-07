arange165: completed generation evidence and first-load handoff

Candidate c605af121e produced these outcomes. Each outcome remains attached to that source commit.

| Request | Generation | Peak process RSS (KiB) | Entry frame (bytes) | Instructions | New checker verdict |
| --- | --- | ---: | ---: | ---: | --- |
| post-3JT6pR | timeout at 7200.1 seconds | 3602900 | unavailable | unavailable | no B |
| post-7d0EC6 | timeout at 7200.1 seconds | 3583648 | unavailable | unavailable | no B |
| post-fSeJSO | generated in 3335.3 seconds | 4395160 | 2104 | 2753372 | first load submitted |
| post-pzCbRM | generated in 3162.3 seconds | 4395136 | 2104 | 2753372 | shared bytecode claim busy |

The two generated objects differ from their respective retained B under bsame.py. The first entry-frame access beyond 512 bytes is B1/R10-1808; the deepest access is B24715/R10-2104. These are static instruction measurements, separate from checker verdicts. Debug mappings and exact object hashes are in instruction-evidence.json. Region 0 has no private aggregate alloca or aggregate memcpy; regional optimized bitcode is 3393128 bytes for the two timeout requests and 3561732 bytes for the two generated requests.

The predecessor analysis stopped because generation errors have no generation.log in the published object directory. The repaired postprocessing reads gen.json error text when that log is absent. Analysis, comparison and packaging then completed without regeneration. vindex claim reserved post-fSeJSO at key 74c10b9dc54dd35b717e7bc6678bedb504f95549ebb9f9af5ed9f0bf4fe9c293; post-pzCbRM returned busy for that identical bytecode/context key. No repeated claim or load was made. The load uses candidate c605af121e verification sources, the recorded context/maps, and a 16 GiB Spark guest outside the generation memory bound.

Relay request spark-relay/req/arange165-1.sh starts the existing arange164 load driver on spark1. Its archive phase is arange164-003. Current transfer address is 10.42.1.20:19965, read from hostname -I. The collector PID is 1160511. Raw output is /workspaces/kprog-raw/arange164/typed/; it automatically records uploaded verdicts through collect.py. At this snapshot the relay request has no response and no checker verdict exists for the changed B. Expected output follows relay pickup and one guest boot/load, usually minutes; no finish time is guaranteed while the relay request is pending.

Counts before -> snapshot: named Tetragon 0/4 -> 0/4; Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6; supplied arm64 264/349 -> 264/349. These are the supplied counts with no new indexed acceptance at the snapshot.

No production change was made in this continuation. Candidate c605af121e and its predecessor commits remain unlanded. The arange164 worktree was saved and dropped after packaging; the unused arange165 worktree was also saved and dropped. Exact continuation actions are in result.md.
