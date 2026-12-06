Native-program evidence and candidate implementation completed; generation and first-load pipeline are running.

Candidate production commits, unlanded:
- a0206a8943 — Preserve exact counted-copy exit registers and comparison.
- b6dec99792 — Read counted-copy lengths at their native operand width.

Counts before -> retained after: Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6. Census reference arm64 263/349; no census refresh or new load verdict yet.

post-fSeJSO native evidence: P0x381c bounds length to 4094, P0x3830 masks the base offset to 16383, map displacement is 144, and P0x3870..0x38c4 copies exactly length bytes. Exhaustive tail checks for lengths 0..4094 give maximum addressed byte 20620 < map value size 25632. The native path is bounded; the retained refusal at B40206/P0x389c records a lost copy-exit relation.

The candidate reconstructs N=max(1,length/8), exit counter 8*N, the transfer register at its native final value, and final CMP at 8*N+8 with native NZCV. W lengths are truncated before shifting. Checks: 4096 loop cases and four matcher exclusions; 8192 final-register/NZCV cases; 20480 compiled high-X-bit W-operand cases; 4095 native-tail lengths. The unfinished a0206 generation was stopped before any claim when the width issue was found; its logs remain.

Running generation PID 49187 (gen.py child recorded by ps) and pipeline PID 49188; raw logs and outputs /workspaces/kprog-raw/arange141/. Expected generation and load completion about 16:15Z. Pipeline compares with bsame.py, skips same or retained B, claims each different B, packages only exit-1 reserved keys, submits 16-GiB KVM guests through relay requests arange141-11.sh/arange141-12.sh, collects results, and adds each verdict. It drops the worktree after submission and saves both candidate commits. Generation uses 3 processes capped at 6 GiB each; guest loads have no generation cap.

Exact next step: inspect generation-exit.txt, comparison-exit.txt, submission-exit.txt, worktree-drop-exit.txt, candidate-comparison.json, load-records.json and jobs.json. Collect only completed first loads (collect.py is automatic on upload); do not repeat claims or loads. Summarize each guest log with vlog.py and bind verdicts to b6dec99792. If a named request gains, restore this candidate chain in a fresh task worktree on current master, run focused checks, and land with wt.sh land; retained accepted B are not regenerated or reloaded. Otherwise retain refusals and obtain the permitted state histogram for the processing-limit representatives before another transformation. Update this receipt and counts from indexed verdicts.

Blocker: generated B and new checker verdicts are pending. No production landing is recorded.
