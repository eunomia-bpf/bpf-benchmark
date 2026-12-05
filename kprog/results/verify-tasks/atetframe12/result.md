# atetframe12 result

Completed: analyzed both generated representatives with /workspaces/kprog-raw/atetframe11/analyze.sh, compared bytecode using bsame.py, reconstructed post-frame slots and source value chains, and recorded the frame cause. Generation status /workspaces/kprog-raw/atetframe11/offset.rc is 0. No production changes landed; acceptance remains Tetragon 0/16 to 0/16.

Blocker: both candidate frames are 704 B, exceeding the standard 512 B frame. The preceding 696 B candidate is smaller; the offset-materialization candidate is saved rather than landed. No checker loads or reservations were made.

Next step: create a new task worktree and resume the smaller source state using /workspaces/kprog-raw/atetframe11/resume.patch (the source state used before the additional offset operands), checking its application against current master. Start from kprog/arm64/arm64_sim_local_bpf.h:ARM64_SIM_L_STACK_RELEASE and kprog/arm64/micro-prog/generate_micro_sim_proofs.py source-SP state handling. Reduce the lifetime or representation of source-SP-derived release state while preserving byte values and tags. The deepest-slot evidence is frames.json; full machine contexts are /workspaces/kprog-raw/atetframe11/offset-origins.json and offset-values.json. The prior smaller-layout evidence is /workspaces/kprog-raw/atetframe10/storage-values.json. Generate only the same two still-refused representatives initially; compare with their retained bytecode, and follow the claim/load/add protocol only if a frame fits 512 B.

No background jobs remain from this session. The atetframe11 worktree is removed after saving its patches; the drop path is recorded in drop.txt. Raw logs and generated objects remain on /workspaces/kprog-raw/atetframe11/.
