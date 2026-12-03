# x86 scalar-lane pointer-shift continuation

The named step is post-ByqAD8, previously refused at B170487 with `R9 pointer arithmetic with <<= operator prohibited`, after 28552 processed instructions. P0x130c clears ECX; it does not shift the bufs map pointer. The predecessor record is `kprog/results/verify-tasks/xrange11/programs.tsv`.

Source base: 40a2a9f26fa0c5937e1352c1abcd7f71e82f3fa4. Saved candidate: f319d033bc8438a77ae2b40c4f7c0117dbaf76fc. Verification code: 2bd897813666ac8b475ef08c9d874681cc8c03e8; the worktree and shared verification scripts matched. Three newly generated B received one load each: current-master post-ByqAD8, candidate post-ByqAD8, and candidate post-q9evfW. Every load followed canonical comparison with retained B. No unchanged B was loaded.

| Application | Before named cohort | After named cohort | Accepted losses |
|---|---:|---:|---:|
| Tracee | 1/15 | 1/15 | 0 |
| Tetragon | 0/2 | 0/2 | 0 |

Only the target and the sole accepted cohort control were regenerated under the candidate. The other 15 verdicts retain the predecessor records; these are cohort counts, not a new all-program census.

## Results

- Current-master post-ByqAD8: refused at B76954, processing limit, 16777217 processed instructions, stack 464. Its final state is in P0x131b's byte-read route, with bufs source and event_data_map destination pointers.
- Candidate post-ByqAD8: refused at B158685, processing limit, 16777217 processed instructions, stack 472. B158345 is the probe-read-user call for P0x11b9; B158685 initializes the following helper-result state before P0x11be/0x11c1. The native guards P0x116e/0x117f and exact helper-call disassembly accompany this receipt. This is a B-side processing-budget refusal; it is not recorded as a P-side decline.
- Candidate post-q9evfW: accepted, 932025 processed instructions, stack 328.

The original hoisted shift is absent around the corresponding native sign branches at B171257/P0x1305 and B171265/P0x130a. The new log has no observed P0x131b copy-read states at B171632 or B171654. Consequently, full dynamic coverage of the original pointer path remains open. The candidate commit's description of passing the former refusal is limited to the changed corresponding instruction sequence; the checker stopped on another traversal first.

## Candidate and validation

The candidate continues saved scalar-lane commits 75d558523d and 6dc3a8a3bf and adds a compiler-variable barrier to the original stack-read index before lane arithmetic. The complete source delta is production +90/-22 across three files; the new edit relative to the saved candidate is one line. The existing scalar-lane, pointer-isolation and invalidation checks report 163 passes. Both regenerated frozen P proof objects are byte-identical to their retained objects. Native P, the checker, its limits, benchmark entry and performance settings remain unchanged.

The candidate has no new named acceptance. It was saved and the worktree removed with the task worktree helper; no production change was landed. Saved patch: `/workspaces/kprog-raw/worktrees-saved/kprog-xrange12-20261203T193907Z/`. The first candidate generation had a macro-continuation syntax error, produced no B and caused no load; its records remain under the raw run directory. The corrected generation completed 2/2 without errors.

Raw run: `/workspaces/kprog-raw/xrange12/`. The compressed logs, summaries, compact register states, native instructions, comparisons and artifact hashes accompany this receipt. No job remains running.
