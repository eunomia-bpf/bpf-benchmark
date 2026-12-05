# Arm64 Tetragon frame candidate verdicts

The completion pipeline finished with exit status 0. Both objects generated from candidate `1b5f52a4ea7d8dec0cc84cf7cd6b1133d39abd96` have indexed stock-checker refusals. The loads used verification source `c65d03ba6587a59916d4e33853e8757c12664b10`. This task read those verdicts and performed zero generation jobs and zero additional loads. Each retained comparison from atetframe58 reports a different object; each changed object was claimed and loaded once there.

| Request | Verdict | Physical frame | First refused instruction | Store | Processed | Generated source |
| --- | --- | ---: | ---: | --- | ---: | --- |
| post-JJoagQ | refused | 560 B | B224287 | 8 B at R10 - 520 | 254294 | C14398 |
| post-BZEDvA | refused | 568 B | B228314 | 8 B at R10 - 536 | 82515 | C14663 |

Both source mappings name `ARM64_SIM_BPF_CALL_bpf_map_lookup_elem();`. The executable-section instruction and embedded BTF line information establish the mappings. The first store has zero in R2 in each checker log. The physical frames exceed 512 bytes by 48 and 56 bytes; each rounds to 576 bytes. These are actual loaded-object frames, distinct from the earlier 568-byte diagnostic frames. `evidence.json` preserves object hashes, executable digests, index keys, contexts, logs, and source mappings. `evidence.py` reads retained artifacts and reproduces the summary without loading objects.

The remaining measured component is physical frame storage at the generated helper-call boundary. The source mapping identifies the call statement; the exact reaching-definition component of each refused store has not been mapped. The next implementation step is to trace B224287's physical spill back to its component at C14398 and reduce the retained physical frame while preserving its type, interval and tag dependencies. post-BZEDvA's corresponding site is B228314 at C14663. No semantic cause for changing the native source or checker is established.

Tetragon representative counts remain 0/2 to 0/2; the scoped frame cohort remains 0/16 to 0/16. The other fourteen requests have zero generation and zero loads in this task. Other applications retain their existing records; this receipt gives no new all-application census.

Neither representative gained acceptance. The eight candidate commits remain unlanded and were saved by `wt.sh drop atetframe58` under `/workspaces/kprog-raw/worktrees-saved/kprog-atetframe58-20261205T235617Z`. The worktree was removed. `provenance.json` lists all eight preserved commits and their descriptions. The transfer server PID 103696 was stopped after matching its command line to the task server. The generation and completion PIDs had already ended. There are no background jobs owned by this continuation.

Exact next step: restore the eight saved candidate commits in a fresh task worktree, map the helper-boundary physical spill to its reaching-definition component, and make the frame reduction. Generate only a still-refused representative from the resulting committed source, compare with the retained atetframe58 object using bsame.py, and claim a changed object before its first load. A representative acceptance is the condition for landing and proceeding to the other fourteen requests.

Raw evidence: `/workspaces/kprog-raw/atetframe58` and `/workspaces/kprog-raw/atetframe59`. The task ends with the measured frame cause and instruction evidence recorded.
