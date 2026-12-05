# arm64 Tracee helper argument types

Retained candidate ef7be7eefb: Tracee named cohort accepted 0/3, refused 3/3. post-BYpc61 and post-JKA8lH refuse at B5949 after 2674 processed instructions; post-xKDiTz refuses at B6818 after 2995. R2 holds a read-only-data map-value pointer while arm64_sim_bpf_probe_load_into declares a scalar base.

This continuation audits all shared-read call sites and retains pointer-tagged addresses in the caller's inline probe read. Source scope is kprog/arm64/arm64_sim_local_bpf.h and its freeze row. The design sentence is step 2: faithful interpreter specialization followed by the stock checker. The load widths, addresses and memory operations retain their semantics.

Raw evidence and continuation: /workspaces/kprog-raw/agenerr17/ and coordinator/cx/agenerr17/result.md. Application-wide counts remain with the coordinator census.

Candidate 347f21df9710f5402afa48d86051d8bd9534d790 adds relocation, read-only-data and code tags to the existing inline probe-read path. Production delta: +2/-1; freeze record: +1/-0. Hook and whitespace checks passed. Each generated object differed under bsame.py, claimed a first load through vindex.py, and received exactly one stock-checker load in the retained arm64 Spark guest setup. The generation process alone had the 6 GB address-space limit. Verification source commit is the same candidate commit.

| Request | Before ef7be7eefb | After 347f21df97 | After processed instructions | After stack bytes |
| --- | --- | --- | --- | --- |
| post-BYpc61 | refused B5949 | refused B27879 | 16777217 | 400+0 |
| post-JKA8lH | refused B5949 | refused B27879 | 16777217 | 400+0 |
| post-xKDiTz | refused B6818 | refused B25720 | 16777217 | 392+0 |

Tracee named cohort: accepted 0/3 and refused 3/3 before; accepted 0/3 and refused 3/3 after. The new verdicts report the checker processing limit. All old and new verdicts remain in the shared index with their objects and source commits. No acceptance gain was recorded, so the candidate was saved and agenerr13 was dropped through wt.sh. The transfer server stopped after all loads were recorded.

call-sites-before.tsv lists every shared helper call in the retained three objects: 440, 440 and 478 sites. It records conservative CFG argument-type unions and available observed argument states; unknown alternatives and unvisited sites remain explicit. All three observed refusing calls pass R1=fp-8, R2=read-only-data map-value pointer, R3=0 and R4=8, against the declared pointer/scalar/scalar/scalar interface. The candidate keeps these pointer-tagged addresses inline. Full audit JSON, exact instruction contexts, object comparisons, guest identities and index receipts remain under /workspaces/kprog-raw/agenerr17/.

Next problem: reduce generated checker state expansion while preserving the source semantics and the one-helper layout. Start from the saved agenerr13 patch series, candidate 347f21df97, the memory-read dispatch around arm64_sim_local_bpf.h:1427 and :1447, and the post-*-refusal.txt contexts in the raw directory. Each next changed object gets its own comparison and first-load verdict.

call-sites-after.tsv lists every shared helper call in the generated candidate objects: 412, 412, 450 sites. Its static type unions and observed states use the same analysis as the retained-object audit.
