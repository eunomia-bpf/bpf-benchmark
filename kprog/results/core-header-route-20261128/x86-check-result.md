# Six-app functional check on c441ba317cc9

Followed todo section0 coordinator2026-11-28T15:52Z and poison/native requirement2026-11-28T19:17Z. Original chain1628589 ended2026-11-28T20:06:40Z. Frozen default check, host CPUs8-15; image unchanged. This check FAILED because Tracee guest unexpectedly exited during native startup. Make check itself returned0; the six-case ledger and controller functional_pass=false preserve the failure.

|app|case exit|native replacements|native-link failures|poison-marker failures|
|---|---:|---:|---:|---:|
|otelcol-ebpf-profiler/profiling|0|14|0|0|
|bcc/set|0|25|0|0|
|cilium/agent|0|99|0|0|
|tetragon/observer|0|288|0|0|
|tracee/monitor|2|169|0|0|
|katran|0|1|0|0|

Tracee baseline completed. During native attachment,169 replacements succeeded and then virtme returned255 (case Make exit2); no native measurement start, terminal app JSON or native workload counters exist. The169 is partial startup coverage, not a functional pass. Both the incomplete corpus run and shim logs are archived. No __kprog_core_poisoned occurrence appears in any app post log. A zero native-link failure count does not account for this guest failure. The default virtme script console went to /dev/null; its source returns255 for unexpected guest exit, including possible panic. The cause is still unknown. No kernel trace from this run is claimed.

OTel/BCC/Cilium/Tetragon/Katran have app statusok and case0. Every nonzero measured post-phase app program ID belongs to a recorded native ID:2/2,17/17,3/3,31/31,1/1 respectively. Existing feature probes and zero-count/internal programs remain outside that measured-coverage claim. Cilium forward/reverse packet-entry counts differ from generator sent counts by11-12calls in both phases; zero senderrors are recorded for that app. BCC captures both phases' active hooks. Tetragon has actual10s workers both phases, but its native early snapshots precede the worker; native policy POST growth during stress is unknown. OTel missed work snapshots before host socat was installed; useful-unwind equality is unknown.

Katran's four workers return0. Baseline sent21351839 packets and balancer entry counted21351839; native sent23120188 and entry counted23120188. All raw senderror counters (including large values) remain in the review; these counts establish entry engagement and do not assert packet delivery or LRU-path equivalence.

Full raw archive:3943members/340415266logicalB, two bounded parts totaling63968222B, every member and original verified. No active raw is removed; duplicate cleanup follows committed archive verification. The diagnostic replay preserves the same image/kernel/app/workload/default six-app settings and adds the existing VNG verbose console option so guest failures can produce a kernel trace. The readonly observer now captures a stress-work snapshot if early samples missed actual stress processes. It reuses the same all-app rule and does not change the benchmark. The full default check is repeated because the frozen check has a fixed six-app order; no app/sample/duration override is introduced.

Not ready for coordinator rotate: Tracee startup failure and the two specific work-evidence gaps remain open. No performance result is reported.
