# Continuation

Production landed at d5ac98942b67eedc8b61b4873b95e777874d35fa; receipt: kprog/results/verify-tasks/aptr10/.
Tracee selected subset 8/15 -> 10/15, retained cohort 8/36 -> 10/36; zero losses.
post-3rjXmg and post-bTxmEa are accepted and indexed. Keep these verdicts.

1. post-DtnFwf and post-rBe7PB: continue from programs.tsv and
refusal-context.txt.gz with the analysis-capacity work. Their original map-store
bounds are preserved; their new refusals process 16777217 instructions.
Start at kprog/verifier_shaping.py pass 4 and native P 0xe5c/0x1314.
2. post-HV0meE: retain the refusal. Native P copies an unconstrained word to
SP+88 and has a 4095-byte copy-loop equality exit. Its 256-byte frame provides
no source bound for the refused read at offset 256. Start with
raw aptr9/post-HV0meE-P.txt and evidence/post-HV0meE-source-bound.txt.
3. post-BiOXhs/post-RuA1jG: the generator must retain source SHF_WRITE and the
loader must create corresponding writable data maps. Start with
aptr10-writable-loader-blocked.patch and aptr10-hook-refusal.txt in evidence.tar.gz,
and kprog/libnativeloader/src/native_loader_trusted.cpp around the defined-data
relocation checks. The pre-commit hook forbids additions to that timing-path file,
even with a freeze-open row. This requires coordinator resolution of the freeze;
the blocked patch was preserved and the writable representation remains pending.

No task generation or load remains active. Generation PID 3183579 completed
with rc=0. The inherited Spark worker PID 1104086 and transfer server remain idle
for the coordinator. The aptr9 worktree was landed and removed by wt.sh.
The next full application counts come from the coordinator census at master.
