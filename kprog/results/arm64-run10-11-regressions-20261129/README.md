# ARM run10 versus run11 binding diagnosis

Follow coordinator2026-11-29T13:17Z item1 under todo section0's2026-11-28T15:52Z block. Compare every recorded program and baseline shape control for OTel, BCC and Tracee, with Cilium as a control. Retain zero-count groups, load errors and original-tag identities. This is existing-capture analysis; timing and installed length changes alone do not prove a lookup fallback.

`compare.py` reuses the existing retained-counter readers. It writes `comparison.json` exclusively. Production code, images, benchmark settings and compiler flags remain unchanged while the coordinator's rotate holds the shared image lock. The second13:17Z task is common constant-key tail-call lowering with live updates, both architectures; source work and existing/captured-Cilium tests follow this diagnosis, with image replacement only after explicit rotate completion.

The retained-counter comparison completed at13:23:59Z, rc0 (0.226s). `comparison.json` retains every row, original tag, zero-count group and baseline shape control; `compare-result.json` retains the execution receipt.

| Hot native program (original tag) | Native run10→11 ns/call | Baseline shape control run10→11 ns/call | Installed native bytes |
|---|---:|---:|---:|
| OTel tracer `97fe0ea589356d49` |277.934→290.482|293.016→292.289|2968→2968|
| BCC sys_exit `0704c0b615b10245` |84.889→93.463|76.680→76.091|504→504|
| Tracee raw_exit `63696dbb67b3069f` |316.579→562.353|488.635→575.603|368→368|
| Tracee trace_sys_exit `69b76d052177f5ff` |364.949→263.259|614.720→445.621|7424→7424|
| Cilium from-container `5aab4cb104333426` |1076.204→1082.056|1044.038→1036.794|952→952|

Tracee's two hot programs move in opposite directions on both sides. Its raw_exit baseline also rose, but substantially less than native; this does not close the native-specific change as a shared shift. OTel and BCC retain native-specific increases. Baseline controls match type/name/translated length, not attachment identity. Equal lengths are not equal bytes or equal executed paths.

Source attribution so far: efda1c107's shape checks select loader aliases; they do not select a generic helper. An already bound map symbol returns before alias selection (`add_native_map_symbol_alias`). `build_native_link_args` builds `lookup_maps` from the selected live map metadata. ARM's helper selector takes an exact full-name `lookup_maps` descriptor before truncated callsites; x86 does the same. Thus an available full descriptor is not downgraded by that selector. This is a source observation, not proof of the plans installed in these runs.

The BCC manifest maps the hot `sys_exit` to `syscount.native.o`. Its maps `start` and `data` already fit BPF object names; the run11 log records this process's HASH maps as key4/value8/max8192 and key4/value32/max8192, respectively (lines203/205). Other BCC processes have distinct maps also called `start`; a global name match is insufficient. Tracee raw_exit's source lookup is `sys_32_to_64_map` inside the compat-task branch, followed by a variable-key `sys_exit_init_tail` call. Run11 records the compat map as HASH/key4/value4/max1024 (line317). The retained run9 P disassembly establishes these references, not run10/11 installed instructions. Native link plans, chosen helper addresses and installed instructions were not captured in run10/11, so a fallback diagnosis is still unproved. No production correction is justified from these counters alone.

The existing native-link regressions now also cover a full-name HASH descriptor competing with a matching generic callsite. ARM tests the emitted local-function call sequence; x86 tests the selected target and verifies the generic callsite was not consumed. A downgrade would fail these assertions. This extends the existing per-CPU collision regression without changing production behavior. `check.py` runs the existing userspace suite under image SH on CPUs16/18, records all output and verifies that the canonical production linker remains byte-equal; its result is collected separately.

The same background job2386930 completed at13:34:21Z: Make rc0, all24 tests passed, 26.901s including compilation. Both full-descriptor cases and the existing per-CPU collision, captured Tracee, join, tail-frame and cleanup cases passed. The canonical production linker remains byte-equal at2,802,976B. `descriptor-check.json/stdout/stderr` retain the receipt, test list and compiler warnings. This confirms direct descriptor selection in the exercised cases; it does not supply the missing run10/11 installed plans or identify the cause of their timing changes. No rerun, guest, production rebuild or image replacement was needed.

Coordinator2026-11-29T14:22Z closes this work item as recorded: all five hot programs retain equal installed lengths, efda1c107 selects aliases only, full-descriptor regressions pass, and Tracee's two hot programs move in opposite directions on both sides. The cause remains open. The coordinator repeats the same per-program comparison on run12 of the next image; no further run10/11 diagnosis or test replay is queued here.


PERF retained-counter composition, 2026-11-29T20:54Z (`composition.py`, `make composition`): all eight exact rational identities and all sixteen original May29 aggregate cross-checks passed (Make rc0, stderr empty, 0.149s). The archived function is compiled unchanged from its AST; the report includes source/log hashes and every raw program row, with the existing >=100-call analysis convention recorded per row. Source a3b97ed13 was published before execution. This is an additional analysis under the coordinator17:17Z variation order.

| App | Native run10→11 ns/call | Within original-program groups (ns) | Invocation mix (ns) | Baseline aggregate change (ns) |
|---|---:|---:|---:|---:|
| OTel | 277.933700→290.482236 | +12.548536 | 0 | -0.724723 |
| BCC | 99.422420→103.100682 | +3.494843 | +0.183420 | -0.837911 |
| Tracee | 266.550459→296.272425 | +29.912882 | -0.190916 | -11.494007 |
| Cilium | 1076.203773→1082.055695 | +5.851923 | 0 | -7.244141 |

Appearance/disappearance contributes zero to all four native changes. OTel has one counted native instance in both runs. BCC sys_exit contributes +3.761657ns through its within-group change, offset partly by other groups. Tracee raw_exit contributes +51.861062ns within-group while trace_sys_exit contributes -21.457784ns; invocation mix lowers the total by 0.190916ns. Cilium combines two counted from-container instances per run, so instance mix remains part of its within-group term. The report keeps instance rows for every group.

These measured increases primarily occur within original-program groups. Native groups use original BPF type/name/tag/translated length; baseline controls use type/name/translated length. Map contents, attachment identities, runtime state, installed bytes and machine conditions still require evidence for causal attribution. The run10/11 installed plans remain an evidence gap. `composition.json`, `composition.stdout`, `composition.stderr` and `composition-execution.json` retain this analysis; original run data and images remain as recorded.
