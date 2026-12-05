# Arm64 release-predicate control dependencies

Candidate `ad0ecd4c136b23cf94110cde25a4bf60fa9a2477` combines the saved arm64 frame stacks and retains control dependencies of tag-word clears through physical spill storage. The new immediate-postdominator calculation follows branch predicates back through spill dependencies. Its transformation keeps the original control flow and scalar values.

Five targeted checks passed: cross-block alignment, arena-offset spill dependencies, diamond control, loop control, and a spilled zero-tested release predicate with an unrelated scalar kept map-eligible. Inputs and stage fingerprints are retained in `/workspaces/kprog-raw/atetframe53` and `identity.json`.

Retained Tetragon cohort acceptance is 0/16 before and 0/16 at this handoff; the two named representatives are 0/2 before and 0/2 at handoff. No new checker verdict exists yet. Other applications and the other fourteen cohort requests were not processed. Retained B at 04a9690c12 (post-JJoagQ) and 26cf83dd07 (post-BZEDvA) remain refused with their own records.

The measured predecessor evidence remains kprog/results/verify-tasks/atetframe52/: post-JJoagQ predicate store B524349, reload B555080 and tag clear B555086; post-BZEDvA predicate store B524235, reload B554513 and tag clear B554519. This session adds a compiler candidate and unit results, with no new instruction-level checker measurement at handoff.

Generation PID 27008 runs two named requests serially, with each generation process limited to 6 GB on CPUs 8–19. Completion PID 32305 measures both physical frames and rounded call chains, compares with retained B using bsame, claims only changed B, packages newly reserved B, dispatches one Spark guest load per B and registers returned verdicts. Retained and busy claims skip loading. Guest loads have no generation memory limit. Raw logs start on persistent storage.

Expected generation and loads finish around 2026-12-05 22:45 UTC. Status files are `/workspaces/kprog-raw/atetframe53/candidate.rc`, `completion.rc`, `completion-status.txt`, `load-results.json`, and `chain-measurements.jsonl`; generation and completion logs are adjacent. Spark relay request is `atetframe53-001.sh`; its response gives the remote worker PID, also retained under `/home/yunwei37/kprog-verify/atetframe53/worker.pid`. The HTTP server PID is recorded in `/workspaces/kprog-raw/atetframe53/server.pid` when started.

Exact next step: inspect completion outputs and preserve each new B verdict with candidate and verification identities. If the named requests gain, land atetframe53 with wt.sh, then generate only the fourteen still-refused requests. Otherwise measure the first refusal instruction, record its cause, save and drop the worktree. The current worktree was created around 22:23 UTC and must be landed or saved and dropped before 2026-12-06 01:23 UTC. No production candidate is landed at this handoff.
