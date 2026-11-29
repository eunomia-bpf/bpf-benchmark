The first frozen ARM TCG case on image `43f4b317480f` completed at 23:12:52Z:
OTel's case exit is 0 and application status is `ok`. All thirteen native
replacements complete with zero load failures. Both programs with measured
post-phase activity have native IDs: scheduler tracepoint 43 (34 calls) and
profiler entry 45 (578,664 calls).

Both phases use the same eleven worker configurations: two each for Python,
Ruby, Node.js, Perl and PHP, plus one stress-ng CPU worker. All eleven return 0.
The ten language workers retain their operation counts, elapsed times and
sinks; stress-ng retains its metrics. Worker commands request ten seconds;
recorded durations include interpreter startup and reach roughly
thirty seconds under TCG. These remain functional diagnostics. No performance
or exact dynamic-unwind parity conclusion follows from these observations.

`arm-otel-result.json` retains the complete program counters and workload output;
`arm-otel-raw.tar.gz` retains the six original result files and the completed
case console. Every archived member was compared directly to its original.
BCC and the remaining four applications are still in the same default check.

BCC completed at 2026-11-28T23:16:38Z: case exit 0, application status `ok`, 23 native replacements and 0 load failures. All 13 programs with measured post-phase activity have native IDs. Worker configurations match between phases; recorded worker durations are [10.71327248] and [12.73157702399999] seconds. Full counters and outputs are in `arm-bcc-result.json`, with the original case in `arm-bcc-raw.tar.gz`. Cilium and the remaining three applications are pending.

Cilium completed at 23:27:50Z with wrapper exit 0 but application status
`error`: endpoint creation returned HTTP 500 after its initialization deadline.
The baseline result is retained; no native workload phase was recorded.
Thirty-three native replacements completed without a logged load failure.
The activated binary's endpoint-wait timeout is 330 seconds; regeneration
completed after that deadline. `arm-cilium-failure/` retains the actual error,
load timeline, binary disassembly and complete raw case. This is a failed
functional case; Tetragon, Tracee and Katran continue in the same check.

Tetragon completed at 2026-11-28T23:54:48Z: case exit 0, application
status `ok`, 91 native replacements and
0 logged load failures. All 13 programs with measured
post-phase activity have native IDs; unmatched IDs are []. Both phases
use the same stressor configuration, exercising eventfd, mmap, UDP, socket,
socket-fd and socket-pair stressors. Socket ports differ: `--sock-port`
13327 versus 14351 and `--sockfd-port` 13427 versus 14451. All other
command arguments match. Worker return codes are
[0] and [0]; actual durations are
[11.032538431999996] and [11.02106747200014] seconds.
Full counters and worker outputs are in `arm-tetragon-result.json`;
`arm-tetragon-raw.tar.gz` retains the seven original case/console records,
each compared directly to its original. These are functional diagnostics,
without an exact dynamic-event parity or performance claim. Tracee and Katran
continue in the same check; the earlier Cilium failure remains recorded.

Tracee completed at 2026-11-29T00:08:20Z: case exit 0, application status
`ok`, 34 native replacements and zero logged load failures. Both stress-ng
workers return 0 with identical commands/configuration: cap, set, sigfd,
eventfd, kill, futex and prctl; actual durations are 10.466834592 and
10.594453744 seconds. Both phases have **zero measured BPF calls**: the
baseline snapshot contains 33 programs and the native snapshot contains two,
all with zero counters. The native shim measurement window is
174.211139–195.314023 guest monotonic seconds; native loading continues to
793.286539 seconds. Application success and completed loading do not show
BPF workload execution in these windows. This case provides no equal-work
or performance conclusion. `arm-tracee-result.json` retains counters,
workers and the measurement/loading timeline; `arm-tracee-raw.tar.gz`
retains all seven original case/console records, each byte-compared to its
original. The result is kept as recorded; benchmark settings are unchanged.
Katran is the remaining case; Cilium's earlier failure remains recorded.

Katran completed at 2026-11-29T00:11:35Z: case exit 0, application status
`ok`, one native replacement and zero logged load failures. Its one active
post-phase program is native ID 16. Both phases use the same four pktgen
thread configurations and return 0. Successful transmitted packets are
2056396 / 2400083; XDP calls are 2056397 / 2400084,
one more than successful packets in each window. Recorded transmit errors
are 7564497 / 7218486 and remain in the result. These counts
do not show VIP/backend map growth: the unchanged entry captured no such
map readbacks. Full thread outputs and program counters are in
`arm-katran-result.json`, with seven byte-compared originals in
`arm-katran-raw.tar.gz`. No performance claim follows.

The complete six-case check ended 2026-11-29T00:11:41.069464+00:00; PID 1810514 exited.
Image `43f4b317480f` remained unchanged. Five application statuses are `ok`;
Cilium reports its retained startup-deadline error. Tracee has zero measured
BPF calls in both windows. Thus the controller's `functional_pass` is false.
`arm-final-result.json` retains every case outcome and active-program IDs;
`arm-check-controls.tar.gz` retains the closed controller and aggregate logs.
Each app's complete case/console archive remains available. The frozen
benchmark, kernel, applications and settings were unchanged. Coordinator
Spark timing follows the existing item 5 plan, with these observations.

After publication, every closed case/control original and corresponding
guest copy was compared directly to its member in the published archives.
Exact duplicates were then retired; `arm-closed-duplicate-retirement.json`
lists every path and archive member. The complete original raw bytes remain
in the six app archives and `arm-check-controls.tar.gz`; historical archive
manifests describe the originals at archive creation. The original terminal
controller is in the control archive, and `arm-final-result.json` remains the
current ledger. Cilium's failure and Tracee's zero-call windows are retained.
