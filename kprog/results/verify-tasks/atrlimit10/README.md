# Arm64 Tracee backend generation continuation

Source commit: `ee0483c7ffe7997f1996bc8024706ab76996b9ff`.
Raw records: `/workspaces/kprog-raw/atrlimit/continuation10/`.

Both requests were generated serially from the task worktree with
`ARCH=arm64`, one worker and `ulimit -v 16777216` (16 GiB).
The captured backend process limit is 17,179,869,184 bytes. Both passed the
LLVM frontend that had reported allocation failures under the predecessor's
4 GiB address-space cap. Each then failed in `/usr/bin/llc-18` (Ubuntu LLVM
18.1.3) with return code -11, SIGSEGV. Both stack traces include
`llvm::MCAssembler::layout(llvm::MCAsmLayout&) + 1231`, followed by
`MCAssembler::Finish`, `MCELFStreamer::finishImpl` and `AsmPrinter::doFinalization`.
The failure occurs during the final `-start-before=prologepilog -filetype=obj`
invocation on `trusted_arm64.bpf.ordered.mir`.

| Request | Retained before | This generation | Seconds | New loads | After |
|---|---|---|---:|---:|---|
| post-BYpc61 | exploration limit at B101875, 16,777,217 processed | backend SIGSEGV | 465.0 | 0 | retained refusal |
| post-JKA8lH | exploration limit at B101875, 16,777,217 processed | backend SIGSEGV | 470.9 | 0 | retained refusal |
| post-tEHD9B | exploration limit at B1132, 16,777,217 processed | retained | | 0 | retained refusal |
| post-xKDiTz | exploration limit at B250708, 16,777,217 processed | retained | | 0 | retained refusal |
| post-1Pr8DN | accepted, 8,823,508 processed | retained | | 0 | retained acceptance |

Tracee's named five-request group has 1/5 accepted before and 1/5 after.
The two attempted requests remain 0/2 accepted. Application-wide and all-program
counts come from the coordinator's master census; this step adds zero checker
verdicts. These compiler failures precede B emission. Their P-side classification
remains open. The generation driver's exit code is zero; both per-request
`gen.json` records report `status=error`.

The retained logs were summarized with the existing log-summary helper before
reading the short branch/register excerpts around B101875. The inherited
post-tEHD9B excerpt was also read. No retained B was loaded again.

The unchanged verification loader source is commit
`8991e944c9c63730bac0b60e84d43ad8ffc7a415`; generation driver source is
`7af777daa2130dff6b77289e410a0e3e1cdbb473`. The loader was not invoked.
The verify-b hash remains
`9e2a2f824b3663bab7ceb995fb6ee0817862ff8cc9a4e8172a2d8ecb537d044e`.
No production source changed. The clean task worktree was dropped after both
compilation attempts ended. No Spark guest was started.

## Next step

Investigate the final LLVM backend crash using
`/workspaces/kprog-raw/atrlimit/continuation10/post-JKA8lH-backend-command.json`
and `post-BYpc61-backend-command.json`, starting from the retained
`/var/tmp/kprog-tmp/atrlimit10-backend/trusted_arm64.bpf.ordered.mir`.
That directory also holds the generated C, frontend/lowered bitcode and
pre-layout MIR. Its hashes are in `retained-backend-inputs.json` on the PVC.
The compiler intermediates remain on the container layer. Full compiler
errors, source/tool identities, generation records and baseline refusal
excerpts remain in the raw directory. Diagnose and repair the B generation
path in a fresh task worktree, then generate changed B and load each emitted
request once with the stock checker. The remaining two exploration-limit
requests start from the atrlimit8 refusal excerpts.
