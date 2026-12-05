# arm64 Tracee helper argument types

Retained candidate ef7be7eefb: Tracee named cohort accepted 0/3, refused 3/3. post-BYpc61 and post-JKA8lH refuse at B5949 after 2674 processed instructions; post-xKDiTz refuses at B6818 after 2995. R2 holds a read-only-data map-value pointer while arm64_sim_bpf_probe_load_into declares a scalar base.

This continuation audits all shared-read call sites and retains pointer-tagged addresses in the caller's inline probe read. Source scope is kprog/arm64/arm64_sim_local_bpf.h and its freeze row. The design sentence is step 2: faithful interpreter specialization followed by the stock checker. The load widths, addresses and memory operations retain their semantics.

Raw evidence and continuation: /workspaces/kprog-raw/agenerr17/ and coordinator/cx/agenerr17/result.md. Application-wide counts remain with the coordinator census.
