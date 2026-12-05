# Tracee arm64 frame metadata packing

Snapshot 2026-12-05T16:05:52.799076+00:00. Candidate 2cd528a990 is saved in /workspaces/kprog-raw/worktrees-saved/kprog-atrframe1-20261205T160552Z; the task worktree is removed. Production has not landed.

The nine named requests at e5269a26719876276a0d0706dac846c272e3fd10 have main/helper frame layouts of 512/24 bytes (seven requests) or 456/40 bytes (two requests); their frames rounded separately to 32 bytes total 544 bytes. These B received no new stock-checker verdict. Their earlier B refusals remain recorded in programs.tsv.

Candidate 2cd528a990e0bd682dfe1f747d1593a8af11a749 uses the complete four-bit metadata layout from 31572f42ac. Sixteen tags share one metadata word. All eleven declared arm64 tag values are 0 through 10, and each complete tag and its read/write operation is preserved. Source instructions and checker behavior are unchanged. Production delta: five insertions and eleven deletions in kprog/verifier_range_shaping.h, plus one freeze evidence row; zero test lines. The design contract is the equivalence of the faithful interpreter and target ISA semantics.

Candidate frames measured: 9/9. For each generated request, frame-evidence.json retains function frames and deepest direct stack-access instruction indices. Candidate main/helper frame layouts are 312/24 bytes (seven requests) and 264/40 bytes (two requests). Rounded chains are 352 bytes.

Named retained acceptances: 0/9 before; 0/9 after. New candidate verdicts: 0 accepted, 9 refused, 0 pending. Tracee arm64 application counts from the sregen1 receipt: 120 accepted and 34 refused before; retained totals remain 120/34 until candidate acceptances land. The coordinator census owns current application totals. No performance work occurred.

Raw logs and workflow scripts are under /workspaces/kprog-raw/atrframe1/. Generation uses its own worktree source, three processes on CPUs 8-19, and a 6 GiB virtual-memory limit on generation only. Guest loads run outside that limit. prepare.py compares each changed B with bsame.py and applies vindex claims before packaging; collect.py verifies returned input/binary identities, records each verdict with vindex add, and resolves equivalent request aliases without additional loads.

## Checker closeout

All nine regenerated B differ from their retained sregen1 B under bsame.py. Eight distinct B/context pairs received one stock-checker load each on spark1. The ninth request, post-XNsb6b, reused the indexed equivalent verdict without a load. All nine are refused. Seven requests stop at a pointer/scalar operation (six at B10133 and post-zxouP5 at B8249); post-LZV15h stops at the interval bound at B5244; post-r9Lp3W reaches 16777217 processed instructions at B15488. vlog.tsv records processed counts. refusal-evidence.json keeps the corresponding twenty-line instruction excerpts. The returned archive and binary/input identity checks passed. No acceptance gain occurred, so the candidate was saved with wt.sh drop rather than landed. Tracee arm64 retained counts remain 120 accepted and 34 refused.

The frame-layout step is complete: every conservative rounded call-chain bound changed from 544 B to 352 B. The remaining stock-checker refusals are separate follow-up problems. Each verdict stays attached to candidate 2cd528a990 and its retained B. No checker, kernel, source program, timing-path loader or performance source changed.
