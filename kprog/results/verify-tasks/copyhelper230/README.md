# Copy base capture frames and incomplete guest run

Candidate `1d9b1fa0a0`, with `9da7d636e4`, generated both named requests successfully. Each entry frame is 488 bytes, compared with 528 bytes at `0ff2fff301`; the rounded call-chain frame decreased from 544 to 512 bytes. Both generated B differ from `ad4842d55f`. Their executable content and context share the same index key; the pair comparison reports `same`.

For `post-fg2gAp`, the pipeline's final progress line was `status counts: {"error": 0, "generated": 2}` at 2026-12-07T17:16:10.277478Z. At inspection the pipeline log had no new output for 7,654 seconds. The guest log had zero bytes and no output for 7,653 seconds. The named PIDs 1816981 and 1801242 received SIGTERM and exited. The guest exit was 255, with no per-program verdict, processed count, or refusal instruction. Its only subsequent console line reports termination on signal 15. The existing claim remains unchanged. This is an incomplete run, with no completed checker verdict.

The missing decision step for `post-vGBOlO` completed with claim status `busy`, owned by `copyhelper229` under the first request. No additional guest or load ran. Claim key: `17686f6b1c9b24fc1fa07da77b1d02fe03d84d006b396fc568952ec173635b41`.

The earlier `ad4842d55f` refusal remains B11633 / P0x1138 after 153,721 processed instructions, source interval [-4096,8190]. The incomplete run supplies no newer refusal mapping. The shorter pointer lifetime meets the static frame limit; the pending verdict prevents attributing any new interval result to it.

Recorded counts before -> after: named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43. These are the carried named/cohort counts; no census or accepted-request generation ran.

Production candidates remain unlanded: `9da7d636e4` — Retain immutable source base for bounded copy intervals; `1d9b1fa0a0` — Capture immutable copy base at the paired reload. This session made no production change because the new B has no completed instruction evidence. Worktree `copyhelper229` was saved and dropped, retaining its commits and patches at `/workspaces/kprog-raw/worktrees-saved/kprog-copyhelper229-20261207T192451Z/`. No task jobs remain. No `copyhelper229` scratch products remained to remove. Generated B, contexts and logs remain under `/workspaces/kprog-raw/copyhelper229/`.

Exact next step: diagnose guest startup without reloading this B, then handle the existing incomplete claim in a coordinated continuation. Obtain a first completed verdict for candidate `1d9b1fa0a0`; land its saved commits on a named gain, or record the first refusal mapping and processed count before changing the measured lowering cause. Blocker: absent guest/checker output and an unchanged outstanding claim. No second load of the same B ran in this session.
