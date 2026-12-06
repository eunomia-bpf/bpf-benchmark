Candidate 7f38dc1d028714d67d62759f6714d697976259dd: Preserve proved arm64 arithmetic operand intervals.
Restored e6c24e47de (saved c52bd2a375 chain). Incorporated the arithmetic operand tag retention from 9da16c8dff while retaining context provenance. Source must facts at post-BZEDvA P0x18c prove x20 a nonnull process_call_heap value and x8 in 0..4. The explicit scalar mask 7 is an identity for those values. Native arithmetic and payload semantics remain faithful.
Design sentence: kprog/docs/design.md specifies a once-verified, faithful ISA interpreter specialized to target native code, followed by the standard static checker.
42 focused committed-source tests passed: 11 arithmetic operand cases, 5 context tags, 10 provenance, 6 spill storage, 5 zero paths, 1 lifetime, 4 induction. A supplemental full-width pointer/index spill case also passed (12-case operand-spill-tests.log).
Current verdict: pending. Pipeline state: generation.
Production landing: none; candidate source retained until generation and first verdict finish.
Tetragon named request post-BZEDvA accepted before 0/1, after 0/1 on landed source. BCC, Cilium, Katran, OTel and Tracee have zero named requests, before and after. Other fifteen retain their recorded verdicts; census totals await a landed gain.
Generation process alone has the 6 GB limit. The Spark guest has 16 GiB. bsame.py compares the retained B from atetframe110. A same comparison stops before loading; vindex claims 0 retained and 3 busy stop, 1 reserved permits the first load, and each actual verdict is indexed once with its verification source commit.
Raw evidence: /workspaces/kprog-raw/atetframe114/.
Next step: Read pipeline-state.json and the completed generation/first-verdict evidence. If refused, continue at the native instruction mapped in instruction-evidence.json; restore the saved candidate chain for the next change. If generation or the guest is running, consume its existing output; keep the current claim and do not regenerate or reload that B.
generate.pid: 580434
pipeline.pid: 580435
Expected completion: generation and first Spark verdict within 25 minutes of launch; generate.rc, pipeline.done, results/atetframe114-001/ and load-results.json are the output markers.
Blockers: none recorded.
