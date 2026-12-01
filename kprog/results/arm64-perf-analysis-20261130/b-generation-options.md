# ARM load-time B work: receipt bounds, P wait, and coordinator choices

## What the logs measure

The590 completed per-thread pairs in load-latency-programs.tsv match a timestamped BPF_PROG_LOAD request to its native-loader replaced line using(pid,tid). Each row retains name, instruction hash, native ID where logged, lines and guest times. The shim timestamps CLOCK_MONOTONIC with pid/tid (shim_state.h371-390), so paired intervals use one monotonic guest clock. run13-load-windows.tsv maps window keys to full paths and stored/uncompressed SHA256. load-latency-apps.tsv aggregates pairs; load-window-evidence.tsv pins measurement markers and late loads. load_windows.py reproduces these tables from copied run13/check4 receipts only.

These intervals include source loading/context resolution, P proof/kernel linking or cache lookup, fresh B generation (including clang), ordinary stock verification of B, P upload/load and logging. They are **upper bounds on B generation time**, not separately measured compiler/B phase durations. Verdict lines are untimestamped and emitted after P installation; the previous unrelated thread's timestamp cannot date them. Retained directories contain no generation.log, commands.jsonl or loader-timing file with per-stage clocks. Embedded failure diagnostics contain commands/results but no start/end clocks. The optional native_loader_timings.hpp fields also lack a dedicated B generation clock. Exact B generation takes60s per program is not supported by these receipts.

Per-app native-load latency follows (seconds; distributions over completed pairs; wall is first recorded load through final recorded replacement, not whole application startup):

| Window | Completed | Mean | Median | p90 | Max | Wall span | B pass / generation fail / verifier fail |
|---|---:|---:|---:|---:|---:|---:|---:|
|run13 OTel on|13|202.170|168.931|480.722|484.832|2628.349|4/7/2|
|run13 Cilium off|56|24.605|19.310|47.822|181.431|1102.588|9/0/47|
|run13 Cilium on|28|26.166|23.117|54.169|58.297|405.680|5/0/23|
|run13 BCC off|23|3.063|3.167|4.557|6.432|12.869|15/0/8|
|run13 BCC on|23|7.282|7.759|8.323|19.214|28.265|15/0/8|
|run13 OTel off|13|337.353|283.810|769.330|816.383|4385.825|4/7/2|
|run13 Tetragon off|90|100.459|23.817|301.538|566.555|9043.979|22/0/68|
|check4 OTel on|13|202.448|162.223|461.047|488.991|2632.290|4/7/2|
|check4 Cilium on|55|17.907|16.603|35.332|49.073|543.390|10/0/45|
|check4 Katran on|1|43.791|43.791|43.791|43.791|43.813|1/0/0|
|check4 BCC on|23|3.184|2.896|4.683|7.698|12.828|15/0/8|
|check4 Tetragon on|83|76.129|21.822|250.732|258.923|6320.906|20/0/63|
|check4 Tracee on|169|65.381|54.852|133.912|375.848|11050.577|56/22/91|

P90 is the nearest-rank order statistic. Intervals overlap (notably BCC's multiple tools), so their sum is not app wall time. Counts include repeated/different loads, not distinct attached policies: OTel has13 replacements and12 final rows. Unfinished requests are right-censored, excluded from the completed distribution and listed separately. Tetragon's90 completions do not measure the cost of finishing287 policy programs. Check4 uses10s functional windows, not timing acceptance.

Load latency is uneven: run13 BCC off has3.167s median and12.869s wall span across23 replacements; Tetragon off has23.817s median,100.459s mean and566.555s maximum, reaching its last recorded replacement after9043.979s with loading still unfinished. OTel off has816.383s maximum and4385.825s span. Check4 Tracee has54.852s median and11050.577s span. These support large generation-inclusive startup cost and long tails, not a universal one-minute cost.

OTel run13 off/on and check4 each record7 B generation failures among13 installed replacements, plus4 passes and2 verifier rejections. Each corresponding OTel guest log has7 clang OOM kills. Check4 Tracee has22 generation failures,91 verifier rejections and56 passes among169 replacements. guest-oom-evidence.tsv pins53 actual OOM lines across run13/check4 wrappers, including the still-partial run13 Tracee log. These are observed guest compiler/memory failures. Generation-fail and verifier-fail distinguish failure before a stock verdict from rejection by the stock verifier. P replacement after either does not imply verified safety.

Check4 also shows incomplete policy: Tetragon287 baseline/82 post rows and Cilium60/48, with replacements after finish; both report statusok. Tracee167/167, OTel12/12, BCC23/23 and Katran1/1 finish recorded replacements before first start requests. These functional observations do not enter the full-timing defect ledger.

## Where P waits on B

loader-wait-sources.tsv pins fourteen source blocks by revision, whole-file hash, lines and block hash. The current-source snapshot and an earlier5f9acbefee block both show the order below; this is source evidence, not a binary/source attestation for d70f85b0.

1. native_loader.cpp3471 load_from_fd resolves the original live program/maps and manifest, then load_or_link_native_blob produces ordinary P. The early load_checked branch is separate from this ordinary post branch.
2. At3539-3636 the post branch creates a per-program proof job and live-map metadata, calls trusted_service.py generate-post synchronously, reads artifacts.json and calls verify_generated_b. run_subprocess1891-1926 forks/execs and blocks in waitpid. trusted_service.py332-340 normalizes metadata and calls the common ISA adapter; arm64/trusted_specializer.py46-107 generates proof/simulator source and runs clang frontend, packet-bounds lowering and clang backend.
3. native_loader_trusted.cpp3293 makes a verify-only request. Its3013-3036 block calls ordinary bpf_prog_load for B, returns its fd on acceptance, and does not install P. The caller reads B's ID and closes the temporary fd through ScopedFd. B is not attached or executed.
4. Only after that try/catch, native_loader.cpp3645-3697 reaches upload_and_load_stub for already-linked P. A B exception is stored as verification_error and P installation still proceeds; a failed B does not gate native performance installation. At3703-3728 the combined verdict records B acceptance/failure and installed native ID. The shim logs native-loader replaced after the library returns.

Thus installation waits for generation/verification to finish or fail, but does not require a positive verdict. Slow/OOM/rejected B delays libbpf receiving the replacement fd and attaching the program. Merely moving P upload above B while still waiting before returning does not remove that attachment/startup delay.

The common shim's quiet check tests whether the last completion is2s old (or180s loop cap); a snapshot takes and releases a per-process write lock. Neither knows that the app will issue no future loads. Tetragon's frozen runner asks for100 positive registry IDs with zero stability delay, not all287 policy programs. A completed load or currently empty queue does not prove policy completion.

## Choices preserving the frozen entry and one P installation path

These are coordinator proposals, not implemented changes. P keeps the same manifest/context binding, load_or_link_native_blob and upload_and_load_stub. No app/program-specific selector is introduced. Any production implementation stays ARM-only while x86 is frozen. None changes runner/, corpus/ driver/workload/config, timing Makefile, samples/duration/stats settings or runtime entry.

| Choice | Code touched | Timing/startup effect | Verdict/completeness effect |
|---|---|---|---|
| Native-loader verification flag: timing bypasses only B; verification uses the same P route with B enabled | ARM policy parsing in libnativeloader, its3539-3643 B block and verdict emission; existing P linking/upload | Removes generator/clang/verifier delay and RAM demand from timing startup; directly matches the operator's verification flag and no verification performance test instructions | Timing must explicitly record B not requested, never pass or rejection. A separate verification invocation supplies real verdicts and needs no performance sweep. Actual complete installation still requires receipt confirmation |
| Pre-generate/cache B with the existing generator; bind live map FDs and verify at load | Existing generate_post, ARM trusted_specializer and libnativeloader artifact lookup/binding | Moves code generation/clang outside startup. Fresh binding and stock verification remain; misses/new shapes can still block | Cache identity covers exact P/entry, normalized program/map/global context, generator/linker/compiler/bounds versions and target ABI/BTF dependencies. Rebind live FDs. Cached bytes are not a cached stock-pass claim; misses do not promise complete windows |
| Put the same B compiler work on the existing compiler/service resource outside the constrained guest | Existing trusted_compile/trusted_service plumbing, ARM producer, loader request and packaging of that resource | Keeps the same generator and blocking order but moves compiler RAM/CPU out of the8GiB guest; compile/transport/verifier latency remains | Obtain the real stock verdict against live guest context; host verification is no substitute. This is resource placement, not a second P implementation or a completion guarantee |
| Reduce generator/compiler cost while keeping it synchronous | ARM producer/generator/compiler resource; existing post call | May reduce long tails, but does not repair the missing full-application completion condition | Verdict semantics unchanged; optional verification engineering, not a requirement to optimize/test verification-path performance |

A cache/offload must use the same producer and binding rules as fresh B, not a second handwritten simulator. The direct flag avoids B compilation in timing while preserving P. Disabled verification needs an explicit not-requested state: today's b_stock_passed=false/b_prog_id=0 also represents real generation failure and must not ambiguously mean skipped.

Deferring B until after P returns is another scheduling possibility, but is not a complete timing solution by itself. A background compiler during the workload competes for CPU/RAM and can OOM; joining it before returning preserves the delay. Deferring until after measurement without changing the frozen framework requires an already-defined external lifecycle/resource arrangement. None is established in these receipts or the current loader. This is not a proposal for a new benchmark wrapper or hidden readiness layer.

An individual-syscall loader cannot infer the end of an application's future load sequence from a quiet interval. A universal guarantee of complete policy needs a real app/batch completion event, not a larger delay, magic count or a lock freezing partial policy. Adding/changing measurement gating in the frozen runner/shim/entry is outside the permission here. The options address the known blocking cost while preserving the entry; actual complete installation still needs later receipts. Neither throughput nor a safety verdict is fabricated to bridge that gap.

Do not repurpose BPFREJIT_NATIVE_LOADER_REQUIRE_BOUND_PROOF as the B-only toggle: load_from_fd currently routes it to load_checked before ordinary post. Simply switching it changes the route. Do not extend timeouts, raise min_programs, alter workloads, serialize apps in a new benchmark layer, hide failed programs or hold a partial snapshot during measurement. Those either cross the frozen boundary or fail to establish the same installed application work.

No production code, image, guest, workload or verification run changed/executed in this task. The coordinator chooses among these source options.
