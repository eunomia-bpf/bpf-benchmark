# Arm64 Tetragon frame component integration

The task restored release, return-tag and fallback-selection dependencies and integrated the external lifetime and scalar-storage stages into arm64 generation. The candidate also reconstructs unchanged frame roots, retains zero-cell forwarding, and handles direct default cells and immediate stores. The standard checker and native source remain unchanged.

Candidate source: `1b5f52a4ea7d8dec0cc84cf7cd6b1133d39abd96`. The worktree contains eight committed changes listed in provenance.json. Production changes are unlanded while the two new bytecode objects are generated.

Focused unit inputs passed for separate reaching definitions, pointer retention, constant reconstruction, differing constants, uninitialized reads, default cells and immediate stores. The test and diagnostic records are beside this receipt; the inputs and commands remain under `/workspaces/kprog-raw/atetframe58`.

The retained objects from atetframe55 have 584-byte physical frames. Reconstructing unchanged frame roots in the diagnostic external stages produced 568-byte physical frames for post-JJoagQ and post-BZEDvA. The current default-cell diagnostic declares 568 bytes for post-BZEDvA, with 1,221 retained dependency-bearing components. These are storage diagnostics; the new generated objects have no recorded checker verdict yet.

Retained Tetragon counts remain 0/2 representatives and 0/16 in the frame cohort. Other applications have no changes in this task. The other fourteen requests follow a representative acceptance.

The detached completion process runs comparison against each atetframe55 object, reserves each changed object through the shared verdict index, and loads only a newly reserved object once on Spark. It verifies the returned archive identities and records the verdicts in the shared index. It stops before a load for an identical object, a retained index verdict or a busy reservation. It applies the generation memory limit only to generation.

Raw directory: `/workspaces/kprog-raw/atetframe58`. Jobs and their expected finish times are in jobs.json. The generation process is producing both requests; finish.py continues through comparison, claim, transfer and collection. The transfer server stays available for the return archive. No production landing has occurred.

Exact next step: read `/workspaces/kprog-raw/atetframe58/finish.rc` and `load-results.json`. If completion succeeded, use those already indexed verdicts, record each actual frame and first refusal instruction, then land the candidate if a representative gained; otherwise save and drop the worktree and name the remaining frame component. If completion failed, inspect finish.log and the per-stage log, correct that stage, and inspect existing comparisons and claims before any load. Do not repeat an actual load. The worktree was created at 23:23Z and must be landed or saved and dropped before 02:23Z.
