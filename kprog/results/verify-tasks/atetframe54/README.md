# Arm64 Tetragon release-predicate candidate verdicts

Candidate `ad0ecd4c136b23cf94110cde25a4bf60fa9a2477` remains unlanded. Its external frame stages generated two representative objects. Both were different from their retained predecessors under the executable-object comparison, each claim was reserved by this call, and each object received one stock-checker load on Spark1. The results were indexed with verification source `c65d03ba6587a59916d4e33853e8757c12664b10`. Earlier verdicts remain with their objects and commits.

| Application / scope | Accepted before | Accepted after |
| --- | ---: | ---: |
| Tetragon named representatives | 0/2 | 0/2 |
| Tetragon inherited frame cohort | 0/16 | 0/16 |

Other applications and the remaining fourteen requests were not generated or loaded.

| Request | Verdict | Processed instructions | First refusal instruction | P mapping | Physical frame | Rounded chain |
| --- | --- | ---: | --- | --- | ---: | ---: |
| post-JJoagQ | refused | 255151 | B13723: call unknown#-1 | P0x454: ret | 552 bytes | 576 bytes |
| post-BZEDvA | refused | 120874 | B13820: call unknown#-1 | P0x4a4: ret | 544 bytes | 544 bytes |

Both checker messages are `invalid func unknown#-1`. The mapped generated operations are `ARM64_SIM_A64_RET_TO(ARM64_X30, ...)`; the logged immediately preceding branch observes the return-tag comparison with R2=0. The measured full frames exceed 512 bytes. The checker's reported stack depths at these first refusals are 472 and 488 bytes respectively. No checker acceptance is claimed.

The predecessor completion exited 1 before any comparison, claim, HTTP server or load: it referenced the missing JJoagQ external-stage object after generating only BZEDvA. This continuation generated the missing JJoagQ external-stage object from the retained candidate MIR, retained the existing BZEDvA object, and completed comparisons, claims, transfer, loads and indexing. Generation alone used the 6 GB process limit; the Spark guest loads ran outside it. The input manifest and remote fingerprints are retained with the checker evidence. P mappings were reconstructed from the same candidate renderer and checked against BTF line records; no B was regenerated for mapping.

The recorded HTTP server PID 48146 was checked against its command line and stopped after the results were collected. The predecessor recorded no server PID. No background jobs remain from this task. The candidate worktree was saved and dropped through wt.sh at 2026-12-05T22:47:21Z, before its TTL, under `/workspaces/kprog-raw/worktrees-saved/kprog-atetframe53-20261205T224721Z`. No production change was landed.

Raw evidence: `/workspaces/kprog-raw/atetframe54/`; predecessor generation and BZEDvA object: `/workspaces/kprog-raw/atetframe53/`. This receipt retains the result archive, both indexed verdicts, comparison and claim records, frame measurements, stage identities, refusal mappings and worktree disposition. The predecessor's five targeted checks remain recorded in its receipt.

Exact next step: a separate bounded task can inspect preservation of the return-address tag at P0x454 and P0x4a4, together with the physical frame bound, using these indexed objects and logs. Keep both recorded refusals. The fourteen remaining requests stay at their prior verdicts. The current measured candidate step is complete; the blocker to landing is zero named gains, with the external frame stages still unintegrated.
