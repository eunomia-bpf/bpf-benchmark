# Cilium run13/run14 lifecycle timeout analysis

Offline inspection on 2026-12-02 at repository HEAD `702e2886de383b1068b2e29d31bf9af893df08f9`. This receipt reads retained logs, JSON, compiler commands and ELF objects. Production lines changed: 0. All recorded numbers and verdicts retain their run identity. The arm64 reporting table remains frozen at [arm64-reported-20261202](../../arm64-reported-20261202/README.md).

## Inputs and counts

Each input directory below is relative to `/workspaces/kprog-raw/`:

| key | retained root | original console log |
|---|---|---|
| R13-off | `arm64-spark-run13/spark-9773/root/workspaces/repository/corpus/results/arm64_qemu_corpus_19700101_000002_419543` | `arm64-spark-run13/spark-9773/logs/20261130T223355Z-cilium_agent-stats0.log:6` |
| R13-on | `arm64-spark-run13/spark-9773/root/workspaces/repository/corpus/results/arm64_qemu_corpus_19700101_000002_575797` | `arm64-spark-run13/spark-9773/logs/20261201T003848Z-cilium_agent-stats1.log:5` |
| R14-off | `arm64-spark-run14/spark-9773/root/workspaces/repository/corpus/results/arm64_qemu_corpus_19700101_000002_843402` | `arm64-spark-run14/spark-9773/logs/20261201T024436Z-cilium_agent-stats0.log:6` |

Inside each root, `metadata.json` and `details/result.json` retain 3 samples, 180 seconds per sample, 1 warmup, and stats off/on/off respectively. `details/apps/cilium__agent.json` retains a completed baseline with three workload samples and `post_rejit: null` in all three cases. The retained counts before and after this analysis are identical:

| key | baseline program rows | post result program rows | completed replacement log pairs | stock B passed | stock B refused |
|---|---:|---:|---:|---:|---:|
| R13-off | 72 | 0 | 56 | 9 | 47 |
| R13-on | 72 | 0 | 28 | 5 | 23 |
| R14-off | 56 | 0 | 55 | 9 | 46 |

These stock verdicts are historical per-load records, including repeated programs; they are not the current per-program verification census. Replacement counts describe the separately logged historical loader operation. Every recorded B refusal stays refused. All three apps retain `status: error`; their completed baseline samples remain recorded. Their null post results provide no completed post throughput or per-call number to recompute.

The run13 progress file lines 183,188-195 records runtime `67ca19e0c308`, loader digest prefix `d70f85b0`, Image `0977c4b2`, kernel prefix `7647a62dea39`. The run14 progress file lines 197,202-203 records runtime `e91d57c92f0b`, loader SHA256 `4bedc5765e09c0e914b36e76a457a7b4345acec03fdd4b40abd87c4e0b5bfb4a`, and the same Image prefix. These loader strings are binary digest records, not Git revisions. Launcher `rc=0` in those progress lines accompanies the app errors above.

## The 1800-second boundary

`corpus/driver.py:67,579-581` starts one 1800-second deadline before baseline startup. That scope includes both starts, warmups, baseline samples, teardown and post samples. The nested startup deadline at lines 737-743 shares the earliest-deadline timer (`:373-414`); it does not replenish the outer budget. `runner/libs/rejit.py:440-483` executes a full 180-second warmup, then sends `measure_start`, then runs three 180-second samples before `measure_finish`.

Times below are guest `CLOCK_MONOTONIC` seconds from the retained shim logs. A socket marker records a request; its response time was not retained.

| key | baseline shim initialization | baseline measure request | baseline finish request | post shim initialization | post measure request | last completed replacement |
|---|---:|---:|---:|---:|---:|---:|
| R13-off | 3.708010 | 195.974968 | 738.327115 | 742.711801 | 1508.118863 | 1845.933875 |
| R13-on | 4.282417 | 196.853461 | 739.380244 | 744.145955 | absent | 1150.645158 |
| R14-off | 4.140909 | 197.006416 | 739.331521 | 743.880191 | 1388.177975 | 1857.713890 |

The outer deadline began before baseline shim initialization, so its expiration is at most `baseline initialization + 1800`. Even an immediate successful post `measure_start` reply would leave three samples requiring another 540 seconds. R13-off's earliest finish is therefore 2048.118863 versus a deadline no later than 1803.708010: a shortfall of at least **244.410853 seconds**. R14-off's corresponding bounds are 1928.177975 and 1804.140909: at least **124.037066 seconds**. Warmups and other work already consume the same budget. This locates the concrete lifecycle failure in the fixed outer deadline combined with accumulated startup/loading work.

R13-off post request is at shim-log line 1280, R14-off at line 1290; neither log contains `measure_finish`. Four and three replacements respectively complete after those requests. `bpfopt/shim/shim_measure.h:48-81` waits for load quiet and takes a write lock before acknowledging start; `shim_native_loader.h:23-34` has a two-second quiet heuristic with up to 180 seconds of waiting. These sources explain why a request alone does not establish sample execution. The retained material cannot distinguish time waiting for the start reply from partial post sampling. Last replacement timestamps include the subsequent cleanup interval and must not be labeled completed measurement time.

## Compile, link, load and attach

| stage | what the retained material establishes | available timing |
|---|---|---|
| Upstream Cilium BPF template compilation, R13-on second start | `bpf_host.o` and `bpf_lxc.o` compiled successfully | 2.978785312 s and 1.653728256 s, respectively, as logged by Cilium |
| Native P linking and B production | Loader path synchronously links P, invokes `generate-post`, generates a proof object, renders C, runs Clang frontend, packet-bounds lowering, and Clang BPF backend | Paired whole-load intervals below; separate link/production clocks were not retained |
| Stock B load and native load completion | Retained stock verdict and same-thread native replacement records | Whole-load intervals include source load, context/map handling, linking, B production/checking, native installation and any intervening waits |
| Cilium attach, R13-on second start | XDP link at 756.159927184; host TCX at 1086.941128720 and 1086.980258560; container TCX at 1095.140248192; endpoint reload completion at 1095.140489552 | Completion timestamps; attach syscall entry/exit durations absent |

R13-on's synchronous endpoint PUT begins at 758.818120304 and logs waiting for generation at 758.833390320. Host template completion is 760.402656880; endpoint template completion is 760.497162512. The first host TCX completion is 326.538471840 seconds after host template completion, and the container TCX completion is 334.643085680 seconds after endpoint template completion. These are elapsed pipeline gaps, containing loading/coordination work; they are not measurements of the attach syscall alone. The API reports HTTP 500, `timeout while waiting for initial endpoint generation to complete: context deadline exceeded`. It fails in `post_rejit_start`, before a post measurement request. This is the synchronous endpoint-generation deadline, distinct from the two 1800-second app failures. The tail does not retain the server's configured deadline or exact response timestamp.

`runner/libs/app_runners/cilium.py:454-486,532-538` requests `sync-build-endpoint: True` and creates the managed endpoints sequentially. The retained error shows the first endpoint (`bpfbench-cepa`, `lxcbench0`, endpoint 2178). The post shim continues loading after that endpoint's reload completion: its last completed pair is at 1150.645158, then `tail_nodeport_n` starts at 1150.646112 with no completion retained.

The following intervals pair `BPF_PROG_LOAD` with `native-loader replaced` on the same PID/TID; they include only completed pairs. Sums overlap across threads; union durations merge those intervals. Both include events during cleanup.

| key | sum of pair intervals (s) | union of pair intervals (s) | longest pair (s) | program, start/end log lines |
|---|---:|---:|---:|---|
| R13-off | 1377.868437 | 803.691626 | 181.430844 | `tail_handle_ipv`, 1252/1284 |
| R13-on | 732.655337 | 398.159072 | 58.297168 | `tail_nodeport_n`, 990/1012 |
| R14-off | 1172.543566 | 719.762824 | 206.860949 | `cil_from_host`, 1262/1294 |

Each log ends with one uncompleted load: R13-off `cil_to_netdev` at 1845.934742 (line 1306); R13-on `tail_nodeport_n` at 1150.646112 (1081); R14-off `tail_no_service` at 1857.714613 (1310). The stock errors accompanying completed refusals all begin `service simulator verification failed before native compilation: Permission denied`. This locates substantial work within the per-load path, but the missing internal clocks prevent assigning the 181/207-second intervals to a particular compiler pass, stock-verifier operation or lock.

## Retained objects and an optimization opportunity

R14-off retains 56 job directories in `details/shim-logs/kprog-verdicts/`: all have metadata, generation logs, four compiler/link command records, generated B objects and artifact manifests. There are 55 completed verdict records and 46 retained verification error files; the final job has generated B but no completed verdict in the log. Its generation is not counted as an acceptance.

Those 56 jobs have **27 distinct tuples of exact P SHA256, entry symbol and complete recorded metadata**. The other **29 jobs** repeat that tuple and produce byte-identical generated C within their groups. Each job ran the same four-step proof/frontend/bounds/backend command sequence. Command records contain only `command`, `returncode`, `stdout`, `stderr`: no start/end clocks.

For example, `post-NosTLE` and `post-fPO9tK` both generate `tail_handle_ipv4_cont`, source SHA256 `89c7a5b5acb643fb92fb4db1bc45f82a3f2c912011c850697683a4555014cc92`. Their ELF executable sections are byte-equal (SHA256 `a4545733e2ed4928bfb6536c4f34b6e7d31d0f4340716459ac678f52a1de6853`), containing 87,216 bytes / 10,902 BPF instruction slots across `.text` and `tc`; their full ELF hashes differ. Section accounting and short disassembly agree. The slot count includes two-slot immediates and helper sections; it does not measure executed instructions or time.

Reusing generated B artifacts for identical P, entry, map/context/global facts and complete source/tool identity can remove repeated compiler work while retaining each ordinary stock-verifier load and each refusal. The observed duplicate tuple/source counts identify candidates, not complete cache keys or a predicted saving. Existing commit `f270bec35dcc529b33357006bf6abb9450d2cd13` implements post artifact reuse; its timestamp is 2026-12-01T02:34:30Z, after run14's recorded runtime creation at 01:00:54Z. None of these three logs has `b_from_cache`. [The cache receipt](../../arm64-perf-analysis-20261130/post-cache-implementation.md) records the later mechanism; these inputs provide no measurement of its uptake or benefit. No stock acceptance is cached as permission to execute.

The bounded next step is to inspect already-retained later generation/cache receipts for this reuse and their source identity. Any further compiler optimization needs internal stage evidence to select it. Raising deadlines or changing the sample/warmup count would change frozen benchmark settings; this receipt makes no such change. No instruction-level runtime speedup is inferred from these lifecycle failures.

## Evidence limits and reproduction

R13's copied roots retain shim verdict text but no `kprog-verdicts/` object directories; the verdict evidence paths point into the original guest `/tmp`. R14 preserves generated B, proof P, metadata and commands. None of the three selected roots retains a dedicated loader timing file, a successful post app result, post sample progress, a socket start-response timestamp, per-stage link/compile/stock-load clocks or complete Cilium startup stdout. R13-on preserves an agent tail inside its API error. These are the specific missing materials for a full compile/link/load/attach duration split.

Source-flow inspection uses revision `97cb392efa4e7b08df6677e802ba105008f0da34`: `native_loader.cpp:3525-3652` (link and synchronous generation/check), `:1891-1926` (child wait), `kprog/arm64/trusted_specializer.py:46-107` (four generation commands). [loader-wait-sources.tsv](../../arm64-perf-analysis-20261130/loader-wait-sources.tsv) preserves source/block hashes. This is source-flow evidence, not an assertion that this exact revision built either retained loader binary. Current `corpus/driver.py`, `runner/libs/rejit.py` and `runner/libs/app_runners/cilium.py` are byte-equal to that revision (SHA256 respectively `dcfcf4f4eb5eed197c8dcb294428749d937bf871de407eeef2838b038d8285c9`, `7147b74fc2c407f64f92f153d6a5bf0bd0edf3aa027078bde53dd97d00bf73ef`, `d35197e6664ab6628df8d675026d2babf04381c74d1d18f610d7d4aca901449e`).

The offline extractor and its complete per-load calculations are retained at `/workspaces/kprog-raw/pactimeout/analyze.py` and `analysis.json`; SHA256 `4a299caac79515f1ed701d3ded42aed05e405ac3c9b44b15c7440a473d859d79` and `525c60d4aab18d83fc5267ea47446208fdb6577b90bcaa9f55aa05cef15e3d90`. Reproduce with `python3 /workspaces/kprog-raw/pactimeout/analyze.py < /dev/null`. It reads exactly the three named run roots, parses logs/JSON and counts existing ELF sections; it starts no compiler, verifier or guest.

Post shim log SHA256, in table order: `ab95c584da86a0ae9011b1c3a45abaaf97630dc5d4b2da43268beab1d5dd690f`, `9009438daea0717d676b2f78ecb76fe5ffe48f9da51961ffb9cfb00f417e3269`, `7e9ca7fad761ef303f38afba011ea0801549113712d4a7886779bbb45bc8f35e`. The first two completed-pair totals/verdict counts agree with the existing [load-latency-apps.tsv](../../arm64-perf-analysis-20261130/load-latency-apps.tsv). The new extraction adds run14, the lifecycle-budget bounds and the retained-object duplication count. Completion of this analysis changes no application verification count and performs no performance run, image rebuild or production edit.
