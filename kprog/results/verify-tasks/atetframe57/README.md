# arm64 Tetragon frame candidate verdicts

The completed atetframe56 pipeline produced both representative objects. Both comparisons with atetframe54 were different; both claims reserved their first loads. The returned archive was collected once, its input, image and output identities were checked, and both refusals were added to the shared verdict index. The stock checker and loader were unchanged. Each object was loaded once.

| Request | Verdict | Processed instructions | First refusal | P mapping | Write offset | Physical frame |
| --- | --- | ---: | --- | --- | ---: | ---: |
| post-JJoagQ | refused | 254300 | B224213 | 0x1420 | -568 | 584 B |
| post-BZEDvA | refused | 80732 | B2345 | inserted spill; between 0x1c4 and 0x47c | -520 | 584 B |

Both writes have size 8. B2345 has BTF line 0 and no direct P mapping; the neighboring mappings are recorded separately. The deepest accesses map to P0x1358 and P0x3044 respectively. Each physical frame rounds to 608 B. The lifetime analyses covered 1624 and 1619 components; the external scalar-storage stage mapped 117 and 113 components while preserving 1218 and 1221 tag-related components.

Tetragon representative retained acceptances remain 0/2 -> 0/2; this frame cohort remains 0/16 -> 0/16. Other applications retain their recorded counts. No application census was run.

The candidate source is b21ef9a539bee4f4ba80d996351f2414917646df, with preceding commits cd81132042 and 5f54041170. The verification code commit is c65d03ba6587a59916d4e33853e8757c12664b10. These objects also include the external stages identified by hashes in provenance.json and preserved in evidence.tar.gz. The source candidates remain unlanded. The worktree was saved and dropped through wt.sh, and transfer server PID 82212 was stopped after checking its command line. No background work remains for this task.

Next step: restore the saved candidate into one task worktree and reduce the remaining 584-byte physical frames, starting with the spill at B224213/P0x1420 and the inserted spill at B2345. Preserve return-tag dependencies, release predicates and fallback-selection predicates. Integrate the external stages into generation before claiming a production result; compare newly generated objects against these retained objects and reuse their indexed verdicts when equal. The other fourteen requests remain outside this step because neither representative gained acceptance.

Raw objects and outputs remain under /workspaces/kprog-raw/atetframe55/. Current instruction mappings and lifecycle evidence remain under /workspaces/kprog-raw/atetframe57/. The evidence archive retains the indexed records, checker logs, comparisons, contexts, identities, external-stage scripts and mappings. verdicts.json records object hashes and index digests.
