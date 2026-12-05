asubptr6 compiler continuation, snapshot 2026-12-05T07:27:52.707652+00:00.

Tracee named cohort: retained accepted/refused 0/7 before, 0/7 after this session snapshot. New generation and first-verdict collection are running. Other applications were not generated or loaded.

Candidate commits, retained in the task worktree:
- 81f230f2c7 Preserve immutable arm64 table values on kernel-address reads.
- f69b004af7 Include platform byte-copy adapters before arm64 readonly values.

The retained candidate B has a read-only table relocation at B9919 and probe_read_kernel at B9926 for post-5BycZy. This read leaves the table value interval unknown. The candidate routes compile-time identified immutable objects through their exact finite byte values and retains the ordinary probe-read fallback for other bases. It also carries forward the saved materialized zero-test and private derived-address changes. Current master supplies tag packing. No stock checker or source application changes were made.

Validation: all 277 valid offset/width pairs for the 72 native read-only bytes matched their little-endian values. Python syntax checks and git diff --check passed. Round1 recorded seven generation errors for a missing platform-adapter include; no B was loaded from round1. f69b004af7 adds the include. Round2 uses fresh outputs, bsame comparisons, shared verdict claims and one first load for each newly reserved B.

Raw output: /workspaces/kprog-raw/asubptr6/round2/. Source and verification identity: f69b004af76023fc890fff13abec723272532dd4. Round2 driver.log and records.json record subsequent comparisons, frames, claims and loads. Application-wide counts remain the coordinator census's responsibility.
