# Tracee state capture recovery

Request: post-3EJcuD, x86 Tracee copy/fill. No production change landed and no ordinary load was added.

Recovered saved candidate 7db62348b4eff74ad1c49a9de270f6b21b0d94f0 onto worktree base d48a95b158. The production file applied; the freeze ledger conflict retained the current master ledger. The recovered production diff is saved at /workspaces/kprog-raw/cptracee7/recovered-candidate.patch and /workspaces/kprog-raw/worktrees-saved/kprog-cptracee7-20261205T172115Z. The task worktree was dropped; background capture reads the retained object on the PVC.

The retained object SHA-256 equals 2b6a9fd465795c00f678b75bf4c90879f758357c8eef4527476bdc39acfbc641, matching cptracee5/source.json. Its indexed refusal remains B138585, 16,777,217 processed instructions, 488 B stack frame, 140,027 B instructions. No B regeneration, bsame comparison or new ordinary verdict occurred.

One replacement diagnostic of the interrupted capture started at 2026-12-05T17:19:28Z. Driver PID 28058; observed guest PID 28653. Raw directory: /workspaces/kprog-raw/cptracee7/diagnostic/. The retained capture shim requests a 1,073,741,823-byte state buffer. The runner uses CPUs 8-10 and a 16 GiB guest, with no 6 GiB generation limit around the guest. It compresses the raw log, then runs analyze.py. At receipt creation the guest was running, console.log had zero bytes, and exit and summary.json were absent. Estimated finish 17:40Z on 2026-12-05, with no imposed deadline. The diagnostic is recorded separately from the indexed ordinary verdict.

Retained scope counts from cptracee3/cptracee5; no census refresh:

| Scope | Before accepted/total | After accepted/total |
| --- | --- | --- |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| arm64 Tracee | 26/31 | 26/31 |
| arm64 Tetragon | 0/2 | 0/2 |
| Copy/fill combined | 33/43 | 33/43 |
| post-3EJcuD | 0/1 | 0/1 |

prior-byte-alias-evidence.json belongs to older B at 5cc926bd20. At that B, low bytes 0..3 of fp-288 are read at B135938 and B136232; enumerated helper destinations are fp-1, fp-16 and signal_data_map. It is a starting reference, not evidence for the candidate B. No new byte-liveness or alias conclusion was made before capture output exists.

Exact next step: inspect diagnostic/exit, console.log, full-state.log.gz, analyze.exit, histogram.json and summary.json without starting another capture. If the existing guest is still running, preserve PID 28058 and PID 28653. When the capture is complete, use the histogram's measured repeated joins and BTF rows to locate the incoming state differences in candidate 7db62348b4, enumerate post-join low-byte reads and helper pointer aliases, and implement a representation change preserving all live bytes and a frame at most 512 B. Start from kprog/verifier_shaping.py:reuse_frame_storage and x86_dead_join_registers; recover the saved commit in a fresh task worktree. Generate only post-3EJcuD, compare against the retained cptracee5 trusted_x86.bpf.o using bsame.py, and stop on same. Claim a different B through vindex before its first ordinary load, add its verdict, and land only when the request gains acceptance. Freeze-open evidence precedes a production commit.

Current dependency: diagnostic output. No ordinary-load claim is pending. The prior diagnostic failed at the restart; its zero-byte output has been preserved. No performance run was started.
