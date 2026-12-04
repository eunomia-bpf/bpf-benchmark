# Copy lowering continuation, round 13

Snapshot: 2026-12-04T08:08:26.182857+00:00. Candidate 5b5e1ac7e0 remains committed in the existing copyhelper11 worktree. This session continued the existing generation and first-load jobs. Production lines changed this session: 0. The predecessor recorded 37,986 passing semantic cases.

| Arch | Application | Requests | Retained accepted before | Candidate accepted | Candidate refused | Pending |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| arm64 | tetragon | 2 | 0 | 0 | 0 | 2 |
| arm64 | tracee | 28 | 4 | 0 | 0 | 28 |
| x86 | tetragon | 2 | 0 | 0 | 0 | 2 |
| x86 | tracee | 8 | 2 | 1 | 1 | 6 |

The before column includes any retained acceptance in the predecessor's 40-request baseline. Candidate columns report only candidate-object verdicts, and pending requests keep their previous verdicts. These are named-cohort counts, not application census totals. Source and logs are named per request in programs.tsv. Each changed object requires its own verdict; no previous verdict was withdrawn.

No landing condition is established at this snapshot. The x86 post-LfbSoQ candidate reaches B144555 at 16,777,217 processed instructions, stack depth 408. That processing limit is not evidence of a semantic type failure. The existing arm64 post-tOqwks driver owns its first-load claim.

Verification uses kprog/verify commit 508fd438b146880fc4b7de0b44b8087745cb7257 and the existing claim/lookup/add drivers. The current shared and worktree verify_guest.py and launchers have matching hashes. The round11 and round12 *identity.json files record tool provenance when each load launches; source_commit.txt pins generation. Logs and index verdicts remain on the PVC.
