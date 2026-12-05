# Tracee independent-tag candidate verdicts

Tracee named cohort accepted before 0/3 and after 0/3; refused before 3/3 and after 3/3. Application-wide totals remain with the coordinator census. This session collected three indexed candidate verdicts and performed zero generation or new verdict loads. One logging-only diagnostic ran on the indexed post-BYpc61 B with the existing source, map context, kernel and loader; its result remains separate from the retained verdict.

| Request | B source commit | Verdict | First refusal B | Processed | Stack |
| --- | --- | --- | --- | --- | --- |
| post-BYpc61 | fe185caade | refused | 13227 | 16777217 | 464+0 |
| post-JKA8lH | fe185caade | refused | 13227 | 16777217 | 464+0 |
| post-xKDiTz | fe185caade | refused | 7565 | 16777217 | 464+0 |

Each B differs from its preceding retained B according to agenerr32 bsame comparisons. Each refusal was already added to the verdict index; verdicts.json preserves the object, context, index key and log paths. The candidate production diff is +3/-1 lines in kprog/verifier_range_shaping.h, with +1 freeze-evidence line. It did not land. wt.sh drop agenerr32 saved its commits and diff at /workspaces/kprog-raw/worktrees-saved/kprog-agenerr32-20261205T144313Z and removed the worktree.

The completed rotating-buffer diagnostic contains 617,270 instruction visits across 20,341 instruction indices. B9869, B9870 and B9871 each appear 1,171 times. BTF maps them to generated line 12041, P 0xec8, cmp w19,#0x4000. B9869 copies w4 to w2, B9870 copies w2 to itself, and B9871 assigns 1 to w1; B9872 compares w2 with 0x4000 and appears 681 times. R2/R4 carry multiple scalar identities and intervals, including signed-32 intervals -12281..16370 and -8186..16372, and unsigned intervals 12289..16382 and 8194..16380. The source operand is ARM64_X19. These repeated interval/identity alternatives are a measured state-growth site; the capture does not establish the sole contributor to the final processing limit. B18954/B18955 at P 0x2d78, the probe-read string helper call, each appear 624 times.

The capture contains the processing-limit line with 16,777,217 instructions, stack 464+0, max_states_per_insn 97, total_states 1,588,115 and peak_states 31,731. The histogram covers all allocated bytes of the rotating buffer, rather than the complete chronological trace. instruction-evidence.json records the instruction-to-P mapping and representative differing intervals; the complete histogram and states remain under /workspaces/kprog-raw/agenerr33/. The raw archive is agenerr33-diagnostic-result.tar.gz, and run.json records the binary identity hashes.

No production change landed. Generation, guest, capture and analysis jobs completed; no job remains pending. This receipt completes the assigned measured-cause endpoint.
