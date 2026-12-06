aframe153: retained arm64 halfword-store diagnostic in progress

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Retained source: b87596916c7ca29a0f4a55df44a4125b9e694a9b; verification source: 7557b629fb.
Retained verdict: refused, 16,777,217 processed instructions, stack 424 bytes; first refusal B9785. The indexed verdict stays unchanged. This task performed zero generations, zero claims, and zero ordinary loads.

Static instruction evidence maps B9785 (r6 &= r0) to P0x3318, strh w10, [x11, w9, uxtw]. It is in the packed stack-tag masked update; B9787 reads fp-200, followed by the masked write at B9789. The diagnostic will measure the state distinctions rather than infer them from the stopping instruction.

The one diagnostic capture of this retained B started on spark1 through relay aframe153-1 (exit 0). Fresh directory: /home/yunwei37/kprog-verify/aframe153-diagnostic. B SHA256: 1905a76e037435c643f9abeca64ed128fae3ff92e7bd529aec01a61e26c6d645. The driver checks this checksum before loading. The transfer archive retains executable mode 0755 for verify-b. No new kernel, base, or image was built.

Running jobs: Spark driver PID 1855784, Spark guest PID 1855792; Workspace upload server PID 567346 on port 19953; Workspace postprocessor PID 569303. Relay aframe153-2 (exit 0) observed guest.log at 928 bytes and an empty driver.log, with no completed state-log file yet. Expected completion: within about 25 minutes of 2026-12-06T05:52Z. The detached postprocessor allows 25 minutes for upload and then exits with an explicit status if the archive is absent.

Expected raw outputs: /workspaces/kprog-raw/aframe153/aframe153-diagnostic-result.tar.gz, diagnostic/full-state.log.gz, histogram.json, store-states.json, instruction-evidence.json, postprocess.log, postprocess.done. analyze.py counts all captured visits and samples the hottest instructions plus B9706..9809; trace_store_states.py counts all distinct state lines and every field alternative over that neighborhood. Capture data and all logs remain on persistent storage.

The saved candidate patch applied cleanly in the task worktree. No new lowering was selected before the measurement. The restored worktree was saved and dropped at /workspaces/kprog-raw/worktrees-saved/kprog-aframe153-20261206T055150Z. No task worktree remains and no production change landed.

Named Tracee cohort: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Other applications: zero generations and zero loads; their counts stay with the coordinator census.

Exact next step: read postprocess.done and the neighborhood in store-states.json; histogram the differing scalar, index, and packed-tag values entering B9785, map the measured distinctions to P0x3318, and record the measured cause. If the capture is still running, inspect the above Spark driver rather than start another diagnostic or ordinary load. Then restore b87596916c in a fresh task worktree, implement the measured semantics-preserving lowering, generate post-TNNfTY under 6 GiB, compare with bsame.py, and follow vindex claim/add for a different B. Land only when the named request gains.

Current dependency: diagnostic capture and upload. The session ends under the no-wait rule.
