# ARM run 8 versus run 9: per-program regressions

Followed coordinator resume `2026-11-29T04:19Z`, after the baseline-scope correction `2ad2e7c21`. This takes priority over items c–e of the 15:52Z block. The committed recipe `40129f640` reads retained hardware records only. Execute `taskset -c 16,18 python3 kprog/results/arm64-run8-9-regressions-20261129/compare.py`.

`comparison.json` retains every stats-on counter row, all zero-count programs, native installations and original-tag matches. All six cases are app ok; every measured native row has an installation receipt. Tracee installs 169 entries in each run, BCC 23 in each; Cilium installs 99 then 64. Cilium run 8's late load failure remains in the report and is separately analyzed in `../arm64-cilium-loadtime-20261129/spark-summary.md`.

| Application / original tag / kernel name | Calls run 8 / run 9 | Native ns/call run 8 / run 9 | Native bytes run 8 / run 9 | Change in contribution to app mean (ns) |
|---|---:|---:|---:|---:|
| Cilium `5aab4cb104333426` / `cil_from_contai` | 584,590,642 / 402,920,387 | 969.439 / 1314.707 | 2464 / 952 | +345.267 |
| Tracee `63696dbb67b3069f` / `tracepoint__raw` | 882,467,971 / 596,222,248 | 256.543 / 580.393 | 368 / 368 | +68.607 |
| Tracee `05d409944483a869` / `trace_sys_enter` | 882,941,481 / 596,560,618 | 218.055 / 334.566 | 7344 / 7392 | +24.736 |
| Tracee `69b76d052177f5ff` / `trace_sys_exit` | 882,467,965 / 596,222,230 | 211.801 / 282.142 | 7376 / 7424 | +14.948 |
| Tracee `6adf12726ae8f38c` / `tracepoint__sch` | 116,282,183 / 84,187,420 | 227.583 / 300.505 | 8256 / 8304 | +2.642 |
| BCC `0704c0b615b10245` / `sys_exit` | 2,418,375,346 / 1,410,653,958 | 84.800 / 98.135 | 1088 / 504 | +5.718 |
| BCC `045c6cb182381f25` / `sched_switch` | 133,159,626 / 93,266,418 | 104.854 / 141.028 | 1536 / 1112 | +1.542 |

The complete native means are Cilium 969.439→1314.707, Tracee 203.133→315.587, BCC 97.457→105.165 ns/call. Baseline means also move: Cilium 988.439→1081.261, Tracee 334.180→399.746, BCC 94.595→95.155. Contribution changes include the changed invocation mix; they are not isolated compiler costs. Kernel names can truncate different functions, so native groups retain original BPF type/tag/name/translated length. Baseline name grouping does not establish tag or attachment identity.

Source inspection narrows the next code comparison. The current BCC manifest binds `sys_exit` to `syscount.native.o:sys_exit`, and `sched_switch` to `runqlat.native.o:sched_switch`; Cilium binds the hot entry to `bpf_lxc.native.o:cil_from_container`. Tracee's manifest has an ambiguous `tracepoint__raw` entry without an explicit symbol, so that tag's full entry must be resolved before attributing its cost to one source wrapper. Source raw-syscall wrappers perform compatibility checks and tail calls; identical entry sizes alone say nothing about the work performed by their targets.

The suggested common-path candidates remain hypotheses. `ee7f45f55` invalidates caller-saved map facts after native calls; `ab9b772c8` additionally clears LR, which BL/BLR overwrite. Current ARM join handling clears all map facts at branch targets (or every word if an indirect branch exists); x86 `f4c989f4c` instead preserves agreed incoming identities. `9c45af5ce` externalizes mutable local globals to bind application data maps. These source facts do not show which candidate executes on these hot paths or establish that prior native work was correct. No source repair or performance claim follows from this counter comparison alone.

Actual installed machine code for both runs is still needed to distinguish generic map dispatch, corrected CO-RE behavior, written globals and callee work. The local raw Spark trees retain counters and shim logs, not installed instruction bytes. The current local stage holds static native P objects, which are not load-time-specialized installed code. Read-only SSH to `root@spark-9773` was denied (`publickey,password`); the existing configured access and retained run-8/run-9 code locations have been recorded as a coordination dependency. No credentials are printed or guessed, no second source/build tree is created, and no image is rebuilt. Continue code attribution using retained code when available, while preserving all current evidence and the frozen measurement protocol.
