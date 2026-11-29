# ARM verified-path native load failures

Item (e) of the 2026-11-29T01:20Z progress line in the 15:52Z coordinator block. This review follows the recorded `trace_ptrace` and `tail_ipv4_ct_ingress` failures through their published nested service archives. It preserves the B verification outcome, native upload outcome and application lifecycle as separate observations.

Run `taskset -c 16,18 python3 kprog/results/verified-load-failures-20261129/review.py`. The script streams the published outer archive parts, opens the nested service/request archives in memory, and records the selected receipts and complete request file inventory. The existing archived sources and products stay in place. Current image and benchmark settings stay as recorded.

The source-backed explanation is abandonment of the final submitted request during application teardown. The two native arming errors occur in historical ARM checked runs from November 27. They belong to the request lifetime, alongside separately recorded B verifier refusals. This attribution is an inference from the retained lifecycle, archived references and implementation; the archives contain the user-space error and service receipts, while a direct kernel branch trace remains supplementary evidence.

| Observation | Cilium `tail_ipv4_ct_ingress` | Tracee `trace_ptrace` |
|---|---|---|
| Guest-start revision | `e494b016f` | `96d6087d8` |
| Final service request / original program ID | 17 / 327 | 11 / 260 |
| B outcome | Generated; packet access refusal at instruction 636 | Generated; scalar memory refusal at instruction 648 |
| Direct native upload | CHUNK returns `ENOENT`, loader exits 1 | CHUNK returns `ENOENT`, loader exits 1 |
| Service exception status | `-5` (`-EIO`) | `-5` (`-EIO`) |
| Final request start → finish, guest wall clock | 1205.523181 → 1253.364744 s | 897.913459 → 932.979122 s |
| Corpus final-status timestamp, guest wall clock | Error at 1249.668628 s | Completed at 917.339073 s |
| Request receipt finishes after that timestamp | 3.696116 s | 15.640049 s |
| Archived map patches / distinct map IDs | 14 / 7 | 5 / 5 |
| Application observation | Frozen 900 s startup timeout; post phase absent | App `ok`; both measured phases have zero active programs |

The underlying kernel errno is 2 (`ENOENT`). The service's [exception handler](../../trusted_service.py#L267) turns the loader's `CalledProcessError` into its generic `-EIO` completion status. Keeping both levels explains the `-5` receipt alongside the text “No such file or directory.” The error text comes from a CHUNK ioctl on an already-open service fd, so its wording supplies a kernel request/upload error rather than a pathname diagnostic.

The implementation narrows the lifecycle cause:

1. [CHUNK processing](../../../kinsn/module/arm64/bpf_arm64_native_lab.c#L85) first obtains the active capsule. [Active-capsule lookup](../../../kinsn/module/include/native_lab_trusted.h#L350) returns `ENOENT` when the active request has been abandoned or its active identity has changed. The service serializes requests through the complete worker attempt, and its error completion follows the failed loader call.
2. [Closing the submitting file](../../../kinsn/module/include/native_lab_trusted.h#L518) marks its job abandoned. The service supervisor lets the current worker finish under its request lock during application shutdown ([trusted_service.py](../../trusted_service.py#L350)). This gives a client exit followed by a surviving compiler/loader attempt exactly the lifetime needed for the observed error.
3. The other explicit CHUNK `ENOENT` site is relocation-map lookup. Both archived linker relocation streams are empty **before** the loader adds map relocations in memory. Every map patch resolves directly to a map in the recorded submission envelope: Cilium IDs 115, 142, 143, 144, 169, 170, 171; Tracee IDs 376, 377, 384, 400, 419. `review.json` reconstructs each packed map reference from its symbol, identity and value offset.
4. [Map relocation construction](../../libnativeloader/src/native_loader_trusted.cpp#L2266) and map-ID collection use those same patches. The loader [reopens and holds their fds](../../libnativeloader/src/native_loader_trusted.cpp#L3042) through CHUNK, maintaining each map's lifetime across the upload. The six recorded critical source sections match their guest-start revisions byte for byte. This makes client abandonment the supported explanation in the recorded path, rather than a disappearing relocated map.

The frozen lifecycle supplies the trigger. [Corpus teardown](../../../corpus/driver.py#L801) stops the runner before its final result is written. Tracee requests measurement finish at monotonic 281.498140 s and still starts its final `trace_ptrace` load at 882.816000 s, 601.317860 s later. Its [300-second stop allowance](../../../runner/libs/app_runners/tracee.py#L246) and [SIGINT → wait → SIGTERM → wait → kill sequence](../../../runner/libs/agent.py#L68) explain how loading can continue through shutdown. The earlier [Tracee attachment audit](../arm64-checked-corpus-20261127/tracee-idle-20261127T164307Z/README.md) already places baseline raw attachment after measurement and records the post phase still loading. Cilium's final-status error explicitly retains the existing 900-second startup cutoff.

Clock and timestamp precision stays visible. The two guest-wall-clock deltas in the table compare recorded Python timestamps. Shim events remain in their own monotonic domain. Archived file mtimes separately place Tracee's final blob and native error 2.265783/2.404055 s after the corpus metadata file; Cilium's blob/error mtimes precede its metadata file by 1.723651/1.484645 s. The Cilium file-write ordering therefore supplies no independent stop-before-CHUNK boundary. Receipt finishing also includes terminal archiving. The strongest common attribution comes from the request lifetime and retained-map implementation, with those timing qualifications preserved.

The upload failures retain their original status, and the generated B refusals retain their packet/scalar causes. The checked-path coverage work and application startup synchronization remain separate follow-ups. This review establishes the supported lifecycle explanation for these two final requests; it supplies a diagnosis while production code, images, kernel, compiler flags, workload and framework remain as recorded.
