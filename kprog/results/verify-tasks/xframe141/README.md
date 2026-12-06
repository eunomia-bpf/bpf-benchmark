# xframe141 result

B at 246ccd400a0e9db06854b6b0d51f2303d4e0e3ce for request post-0s9h2j
was refused after 16,777,217 processed instructions, first refusal B431616.
The completed xframe140 checker log was summarized with vlog.py. Its indexed
verdict was found by lookup; this task made no repeated claim or ordinary load.
Executable BTF record B431615 exactly matches reconstructed source line 5551,
X86_SIM_L_STACK_VALUES_ERASE(68ULL, X86_WIDTH_32), attributed to P0x1490,
MOV DWORD PTR [rsp+4],r12d. The bytecode at B431616 is an immediate load.
Frames remain 456+0 bytes, rounded chain 480 bytes; B has 440,931 slots.
This records the processing limit and instruction attribution; the leading
processing sites will come from the new full-run profile.

The saved 246ccd400a lowering chain was recovered on current master in the
xframe141 task worktree. Its 222 distinct recovered tests pass. No new
production transformation or production commit was made. xframe140 was saved
and dropped after its completed pipeline; xframe141 was saved and dropped
after source reconstruction and tests. Their saved commits and patches stay
under /workspaces/kprog-raw/worktrees-saved/. No candidate was landed.

Counts before -> after (supplied application counts; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
Each retained verdict stays with its B and generating commit.

One full-run diagnostic of this B is running under PID 327383, started
2026-12-06T20:27Z; expected finish about 2026-12-06T20:32Z.
Its driver is /workspaces/kprog-raw/xframe141/diagnostic/run.sh, using CPUs
12-15 and one 16 GiB guest, outside the generation memory limit. It records
full-state.log (then gzip), visits.tsv, terminal.json, histogram.json,
analyze.log, analyze.exit and finished.utc in that directory. This diagnostic
adds instruction evidence only; the indexed refusal remains unchanged.
It uses the retained full-run counter probe with 524,288 instruction slots
and the existing state-log capture. Neither kernel nor checker is changed.

Exact next step: inspect diagnostic/{exit,analyze.exit,finished.utc}; summarize
its checker log with vlog.py, then publish the full-run counter totals and
leading mapped sites from histogram.json. Do not repeat this diagnostic or
claim/load the retained B. Restore 246ccd400a in a fresh task worktree on
current master, change the leading measured sites together while preserving
P semantics and the <=512-byte frame chain, run the affected tests, commit,
generate post-0s9h2j, compare with bsame.py, and claim/load only a different B
once. A named gain permits landing and generation of the other still-refused
named requests from the recovered list. The profile is the only pending
input to that next lowering change. The session ends under the no-waiting rule.
