# Tetragon counted-loop continuation

The eight named x86 Tetragon generic_kprobe_process_filter requests have 0/8 accepted and 8/8 refused before this step and after it. These are the task cohort counts; application-wide totals remain with the census.

Candidate `61e84f3c073301fd344d17362750caf8c3ce7c5d` adds 126 production lines to preserve the scaled native counted-loop bound across helper calls. Its retained B was loaded once by xtetfilter5 and refused at the stock checker's processed-instruction limit. The log reports 16,777,217 processed instructions against a limit of 16,777,216, stack depth 496, max_states_per_insn 91, total_states 680254, and peak_states 3579. The final instruction is B35766, an equality comparison. The earlier scalar-pointer refusal remains recorded with its earlier B.

Candidate `2a7e0e0dd8` adds the predecessor's 28-line equivalent ordered-equality comparison representation on top of `61e84f3c07`. The native CFG proof matches one scaled loop, rejects six mutated inputs, and checks 6,630 ordered-exit cases. Python compilation passes. The native bound is formed at P0x16d3..16d5 after capping the input at 3; P0x1d34 increments by 4 and P0x1d38..1d3b tests the bound.

All eight requests generated successfully at `2a7e0e0dd8`. Each comparison with the retained B at `61e84f3c07` returned same via bsame.py. Each vindex lookup returns the retained refusal. This step performed zero claims and zero loads. All eight share B digest `e209ff56d5bf9245cd49c42e03471ba79c2ecdc1f4a9496705aaa525fae902f1`. Their contexts, objects, and retained log are named in verdicts.tsv. kprog/verify source commit: `42fcceacadeccb063f960d8a1beeaca6b036c403`.

Both candidates remain unlanded because the named requests have no acceptance gain. The worktree was dropped through wt.sh and saved at `/workspaces/kprog-raw/worktrees-saved/kprog-xtetfilter5-20261204T194215Z`. Production changes landed: 0 lines. Candidate production delta: 154 added lines; test-code delta: 0.

Raw evidence: `/workspaces/kprog-raw/xtetfilter5/validation.json`, `verdicts-0/`, `check-loop.py`, and `round6/{source.json,validation.json,run.log,limit-location.txt}`. The run PID 288772 has exited. Every raw log and generated B remains on /workspaces.

Next step: restore the saved candidates in a new task worktree and investigate checker state growth through the native P0x1d1c..2137 loop. Start with `kprog/verifier_shaping.py` functions `x86_scaled_counted_branches` and `x86_countdown_branches`, the retained object and log in verdicts.tsv, and `round6/limit-location.txt`. B35766 maps to generated C line 7035, with scalar values loaded from frame offsets -360 and -384. Keep the existing eight refusals indexed; generate only a further changed candidate and load each new B/context once. The current blocker is the processed-instruction limit; no production change was landed.
