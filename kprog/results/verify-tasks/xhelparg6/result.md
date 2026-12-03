# Next step

Completed xhelparg6: production 90e302c1e4acbb7cd10ef7355483d51048a4198e landed and pushed; Tracee named cohort 7/13 -> 9/13, remaining six 0/6 -> 2/6, two gains and zero losses. Newly accepted: post-7t9BDI and post-GJJQGA. Thirteen generations, six changed-B single loads, seven unchanged-B retained verdicts, thirteen unchanged-P comparisons. Worktree removed; generation and load jobs finished.

Exact next task: preserve the range relationship in post-LfbSoQ's unsigned cap before bpf_perf_event_output. Start from this directory's remaining-range-P.txt, P-origins.txt, refusal-windows.txt and programs.tsv, then pass 2 in kprog/verifier_shaping.py and the x86 CMP/flags/JCC translation. P+0x32c3 loads u16, +0x32cb compares EAX with 32000, +0x32d2 caps it, +0x32d7 adds 137 and +0x32dc zero-extends AX. P bounds the output size by 32137 for event_data_map value_size 32536. B197432 constrains a masked temporary, but B197439-B197442 leaves R5 at u16 maximum 65535; B197477 is refused. Generate the next changed B from the next task worktree; compare against /workspaces/kprog-raw/xhelparg6/gen/ and load only changed B once.

Separate remaining problems: post-GGEWu5 reaches the processing limit at B46446/P+0x1089; post-O6Ccyo at B94755/P+0xf64 memset; post-q5UtGl at B31770 bookkeeping near P+0xcff. Their full logs and bounded register/branch windows are retained here. No P-side defect was established. These should be separate loop-shaping tasks. Current whole-application totals await the coordinator census.

Blockers: no infrastructure blocker; four stock-verifier refusals remain. No generation/load process remains.
