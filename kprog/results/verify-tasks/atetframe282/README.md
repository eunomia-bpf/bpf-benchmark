atetframe282: move an existing native lookup branch before helper ABI release.

Candidate ae4f459cef668b7d1938987771b38b036fb8ea28 — Apply immediate native lookup branches before ABI release (task worktree; pending verdict).
Base: afe8051b814c3c89a57cf8d0b8e1ced37b1d074f specialization restored on task base 9b04fc5c02.
Design basis: kprog/docs/design.md specialization step 2, compile-time specialization of the faithful interpreter I to P produces B for the standard checker.
At P0x1900 the native lookup is followed immediately by CBZ X0 at P0x1904. Move this existing branch decision before helper ABI release; both successors perform the complete release and clobbers before continuing. Lookup arguments, payload, MAP_VALUE tag, native branch targets and helper order stay intact. Full-width immediate X0 tests only; alternate entries and indirect branches keep ordinary lowering. The P0x190c lookup and P0x1910 comparison retain their native dependency.
Validation: 7 lookup-comparison/branch tests, 2 release tests and 11 provenance tests passed (20 total). The host C branch test executes null and nonnull payloads for CBZ and CBNZ, checking lookup arguments, output payload/tag, complete clobber count/order and both successors.
Retained B at afe8051b81 remains refused after 16,777,217 processed instructions, stopping at B7821, frame 416 bytes; its P0x1900 captured release has 886 visits/reconstructed snapshots. This retained B was not reloaded.
Current stage: generation. Generation is running under its own 6 GiB limit. No new B verdict or release-state count is available yet. Named application counts remain recorded counts; pending generation is not counted as accepted.

Named counts before -> current:
BCC 0/0 -> 0/0
Cilium 0/0 -> 0/0
Katran 0/0 -> 0/0
OTel 0/0 -> 0/0
Tetragon 0/1 -> 0/1
Tracee 0/0 -> 0/0

Processes: generation PID 1246275; pipeline driver PID 1248771. Expected pipeline completion by approximately 2026-12-07T06:59Z; driver has a 25-minute deadline from launch.
Raw output: /workspaces/kprog-raw/atetframe282/; generation.log, generate.rc, comparison.txt, claim.json, load-results.json, measured-result.json and release-count.json. Spark request will be spark-relay/req/atetframe282-001.sh. Workspace address read with hostname -I: 10.42.1.20. Transfer endpoint port 38425. A 16 GiB Spark guest load runs outside the generation memory limit.
The detached driver compares regenerated post-JJoagQ against atetframe276 with bsame.py, stops for same B or retained/busy index claims, and loads a different reserved B once. It indexes the verdict, summarizes its log, counts captured P0x1900 release-store visits and reconstructed states, and lands on acceptance or saves/drops on refusal. release-count.json reports captured counts, not complete-run state totals. Full capture stays compressed under results/atetframe282-001/.
Exact next step: read pipeline-state.json and pipeline.error if present; after completion read measured-result.json, release-count.json and vlog.txt, verify frame at most 512 bytes, and commit a completed receipt with the measured verdict and state counts. If release-count.error exists, correct the instruction mapping from the retained generated C/BTF and analyze the existing capture without reloading B. If pipeline stops pending, continue the existing reserved load; never claim or reload a completed B. Confirm wt.sh landed or saved/dropped the task worktree. No production landing yet.
Blockers: none identified; only generation and its dependent first-verdict pipeline remain running.
