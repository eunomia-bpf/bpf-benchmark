# arm64 Tetragon peak-frame breakdown

Tetragon named-cohort acceptance remains 0/16 before and after. Other applications were outside this task. Production commits: zero. New claims: zero. New checker loads: zero. The frame-breakdown and measured narrowing step is recorded; the compiler problem remains open.

| Request | Peak B | Direct live bytes | Live slots | Frame bytes | Rounded bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| post-BZEDvA | 138986 | 644 | 83 | 680 | 704 |
| post-JJoagQ | 179530 | 640 | 83 | 680 | 704 |

Each program has 83 allocated cells touching the peak, totaling 680 allocated bytes: 136 bytes of pointer-representation cells (original MIR cells 0-16), an 8-byte packed tag word (cell 17), 32 bytes of address-taken helper storage (cells 18-19), and 504 bytes in 63 register-spill cells. The register-spill cells carry scalar and pointer uses that the MIR declaration alone does not distinguish. They are recorded as unresolved rather than assumed to be scalar storage suitable for map relocation. Partial byte liveness accounts for the difference between 680 allocated bytes and the 644/640 direct live bytes.

frame-summary.json names every peak cell, original MIR cell, size, live byte count, access-width counts, first/last live B, number of live intervals, and the interval containing the peak. The full set of intervals is retained in /workspaces/kprog-raw/atetframe31/frame-breakdown.json.gz. Both byte sums were checked against their peak masks. This is a direct-frame liveness analysis; address-taken helper storage is classified separately.

The measured candidate applied the existing scalar-width transform before arm64 frame-cell reuse. Each LLVM compilation succeeded, narrowed zero cells, and retained a 680-byte frame. The candidate used unmodified shaping code at task-worktree base d9e4defd0b with retained packed MIR from atetframe26. It was measured directly from retained MIR, rather than presented as a fresh full gen.py run. Both candidates differ from the atetframe28/measure-bytes objects according to bsame.py; the compared paths and results are in measurements.json. With no frame reduction or acceptance gain, no production source change was made or landed. The unchanged 704-byte rounded frame did not enter the claim/load path.

The local u32 proof clears register facts at block boundaries. flow.py evaluates the same transfer rules with predecessor intersections, retaining entry uncertainty and implicit register definitions, and records whole-slot u32 candidates. This is an experiment rather than a production implementation.

The cross-block u32 experiment completed. Its results are retained in flow-progress.json and /workspaces/kprog-raw/atetframe31/flow.json.

Raw inputs and outputs are retained under /workspaces/kprog-raw/atetframe31/. Source MIR is /workspaces/kprog-raw/atetframe26/mir/{BZEDvA,JJoagQ}.mir.gz; offset/original-cell mappings are /workspaces/kprog-raw/atetframe26/frame-map.json. The read audit starting point remains kprog/results/verify-tasks/atetframe28/peak-read-summary.json. Generation-process limits were applied to the compiler measurement only. No guest, timing or performance job ran.

The rounded reduction required is 192 bytes (704 to 512). For a single 680-byte frame, removing 168 raw bytes reaches 512 before any other callee frames; the actual chain must be measured after transformation. A sharing-only scheme cannot explain away the recorded direct-live masks.

The completed cross-block analysis found zero u32 cells for post-BZEDvA and one for post-JJoagQ (cell 0). The scalar-width transform narrowed zero cells for both programs. No additional B was compiled from those unchanged MIR transforms. All task processes completed.
