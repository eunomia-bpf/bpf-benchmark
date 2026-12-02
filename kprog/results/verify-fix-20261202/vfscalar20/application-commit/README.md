# vfscalar20 candidate committed after the Tetragon application check (coordinator, 2026-12-02 21:1xZ)

Candidate: candidate.patch (x86_sim_local_bpf.h, x86_abi.py, packet_bounds_ir.cpp), source commit in source-commit.txt, verification tool commit in verify-commit.txt.
Tetragon application check on newly generated B, 116 requests: refused->accepted 16, accepted->accepted 18, refused->refused 81, refused->generation-error 1, accepted->other 0.
Newly accepted entries: generic_kprobe_actions, generic_retkprobe_actions.
The all-program check of this commit runs after it, outside the exclusive window (COMMON.md, commit after the application check).
