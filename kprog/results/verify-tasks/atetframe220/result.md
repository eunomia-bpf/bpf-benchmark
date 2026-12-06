atetframe220: pack clipped release endpoints into comparison lanes, 2026-12-06.

Production candidate 52721cd666e0944886b9d2ab4a3485dc9295e870 — Pack clipped release endpoints into independent comparison lanes.
Restored the e15887d196 ordered byte-release route. Each tag update uses one packed endpoint scalar, one temporary, and the loaded tag word. Logical paired tag words retain all sibling nibbles. Larger arenas retain the existing interval loop. Design: "compile-time specialization of trusted interpreter I to P" (kprog/docs/design.md).
34 focused tests passed, including exhaustive interval arithmetic and execution of emitted bytecode against the interval formula.
Read predecessor complete.json once: 47d5384cb9 measured 600 B, 258058 instructions, 3664 accesses below fp-512; no claim or load. Its captured ordered MIR contains 72 objects totaling 600 B; e15887d196 contains 60 totaling 504 B. The increase consists of 12 unnamed 8 B objects. predecessor-frame-objects.json names every MIR object by id, size, reference count and first reference. The candidate removes the separate endpoint temporaries in the tag update.

Named counts: Tetragon 0/1 -> 0/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Application totals belong to the coordinator census.
Pipeline state: needs-continuation.
Generated frame 600 B; instructions 234657; accesses below fp-512 1805.
Worktree outcome: drop; landing hash: none.
Pipeline error: /workspaces/kprog-raw/atetframe220/pipeline.error.

Raw outputs: /workspaces/kprog-raw/atetframe220.
Active processes: driver PID 397399.
Generation launched 2026-12-06T21:30:5xZ; expected within 15 minutes. Driver completion expected within 30 minutes of launch. Outputs: generate.rc, frame-evidence.json, complete.json; eligible changed B additionally gets candidate-comparisons.json, atetframe220-001-result.tar.gz, load-results.json and diagnostic-summary.json.
Exact next step: Read frame-evidence.json and diagnostic-captured-mir.json. Compare the endpoint-packed frame objects with the 60-object 504 B baseline in predecessor-frame-objects.json. Start the next change from e15887d196 and remove the measured additional spills; this candidate was not claimed or loaded.
Blocker: post-BZEDvA has no accepted landed B.
