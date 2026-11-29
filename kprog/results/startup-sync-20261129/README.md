# Common program-load synchronization

Coordinator correction, 2026-11-29T03:18Z: the source experiment below changes the frozen baseline measurement. The forward correction restores `shim_native_loader_enabled()` on the program-load scope, preserving the native-phase scope from `61210bef0` and the historical baseline timing. The freeze-open row is closed for this experiment. Tetragon's policy-work gap remains reported as measured; subsequent images retain the historical baseline scope. The commands and outputs below remain the record of the superseded source experiment.

Item (b) of the 2026-11-29T01:20Z progress line in the 15:52Z coordinator block. The paired [Tetragon capture](../tetragon-policy-parity-20261129/paired-summary-3.md) measured baseline workers while original loads continued, and native workers after loading. The source correction removes the native-enabled exception from the existing `BPF_PROG_LOAD` read-lock scope in `bpfopt/shim/libbpfrejit_shim.c`.

In the superseded source experiment, both phases updated the existing load-completion timestamp and held the same lock across an intercepted load. This moved the baseline snapshot and changed the frozen measurement. Current image `4ac11a36f634` was built before that experiment and retains the historical native-only scope.

Recorded command: `taskset -c 16,18 python3 kprog/results/startup-sync-20261129/check.py`. It invoked the existing component Make recipe with GCC syntax checking and `/dev/null` as the target, recorded the dry run and compiler output, and compared the existing canonical shim bytes in memory. The image and base products stayed in place. These historical checks cover the source experiment; the preserved native-only scope governs subsequent measurements.

Source experiment `b698920e1` passed the recorded dry run and GCC syntax check at 02:44:23Z. Both commands returned zero, compiler stderr is empty, and the existing 470,752-byte source-component shim stayed byte-identical. Those compilation checks describe syntax and product preservation; the coordinator's correction above governs the measurement behavior and subsequent images.
