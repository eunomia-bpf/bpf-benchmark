# Byte-preserving spill provenance experiment

Base master: 87bb8de7b7. Production commits: zero. Tetragon named cohort: 0/16 before and 0/16 after. Both retained representative frames remain 680 B, rounded 704 B. Other applications were outside this task. New candidate frame measurements are pending; no checker load or verdict-index claim was issued.

Restored the atetframe28 Python candidate on current master, which already contains the packed stack-tag update. Added an experimental byte-provenance prepass. A four-byte store invalidates only roots of its written bytes; untouched upper bytes keep their facts. Equivalent surviving private bytes provide alternate roots. A full read may be reconstructed from two words using a register whose previous value is dead. Volatile and escaping stack slots retain their exclusions. The prepass currently runs through measure.py, before the restored recomputation and storage-reuse passes; it is not yet integrated into frame_allocation.

Four focused cases passed 512 deterministic input comparisons for the observed output register. Three boundary cases passed: preservation of partial stores, preservation of volatile accesses, and predecessor disagreement. Python compilation passed. These checks cover the experiment; final source generation and object verification remain pending.

Instruction evidence in partial-store-evidence.json records the first full stores, reads and partial stores for the six named slots. BZEDvA has 3,486 / 2,038 / 2,957 partial stores to slots 459 / 460 / 461. JJoagQ has 3,909 / 2,996 / 898 to slots 454 / 455 / 456. Each writes bytes [0,4) and leaves [4,8) intact. The restored pass clears every dependent whole-slot fact at these writes. The new experiment preserves per-byte facts and may use a surviving equivalent root.

Background measurement wrapper PID 48541; Python PID 48544. Status at receipt: running. The wrapper limits generation to 6 GB and CPUs 8-19; it starts no guest or timing job. Outputs: /workspaces/kprog-raw/atetframe29/measure.log, measure.rc, measure/{BZEDvA,JJoagQ}.bpf.o, measure/measurements.json. Estimated completion: 2026-12-05 18:00 UTC; this is a scheduling estimate. The task worktree remains /var/tmp/kprog-worktrees/kprog-atetframe29 while its measurement runs; its TTL is three hours from creation.

All candidate changes and test drivers are preserved in this receipt. The candidate has not been committed as production or landed. Next steps are specified in result.md.
