# arm64 per-program verification continuation

The check 6 request set contains 349 requests: 325 have P and 24 have no recorded P.
At continuation, 289 recorded-B loads had completed: 123 accepted and 166 refused;
all 289 matched their check 6 verdicts. The HEAD generation directory held 42
completed records. Its 42 cache keys match the committed-source snapshot
`d046ba65a7b1635b662806e5da7563f742a91f26` used for the remaining generation.
The 325 requests have 232 distinct complete generation cache keys. Each request
receives a separate kernel load, including requests that share a generated B.

The initial logging experiment was committed as `4cf8d9539495` and cross-built
as recorded in `build-verify.sh` and `build-verify.log`. The fidelity protocol
uses the original `verify-b` binary and `LEVEL1 | STATS` logging. Kernel
`bpf_vlog_finalize` returns `ENOSPC` when `len_max > len_total`; the inherited
control logs include this errno. The trial output directory
`verdicts-stats-trial` is retained separately from `verdicts-control`.

Three inherited control log gzip files could not be decompressed; their
matching JSON verdict records remain present. All raw files are retained.
The raw samples, prior attempts and continuation logs are in
`/workspaces/kprog-raw/verify-arm64-20261202/`.

The verification kernel Image MD5 is `065adde5e59bd2c7e5849a33265ac514`.
Host generation and guest loads use lab CPUs 16-19.
The recorded-B fidelity control and generated-B baseline continue in that raw
directory; the completed tables will be stored under
`kprog/results/verify-baseline-arm64-20261202/`.

The continuation guest CPU is QEMU `max`. Earlier attempts used
`cortex-a57`; their logs and sampled PCs remain in the raw directory.
The sampled paths included `__uaccess_ttbr0_disable` and
`_inline_copy_to_user`. The kernel Image, recorded B and verifier logging
protocol remain the same across this guest CPU model change.

Generation completed for all 325 requests with P. `generation.json` records
the per-application totals, input-set digest and ELF checks.
`generation.jsonl` records each native input, metadata, cache key and B digest.
The 24 requests with no recorded P are counted separately.
