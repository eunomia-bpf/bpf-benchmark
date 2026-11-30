Coordinator 2026-11-30T02:11Z requests simulator state outside the eBPF stack,
while retaining the stock 512-byte limit and verifier implementation. The
interrupted PERF session left an x86 byte-arena and loader-relocation change.
Pointer representatives stay in verifier-tracked local cells; writable byte
storage cannot substitute for those pointer facts. Both direct and aliased
reloads must use the saved representative.

`host-check` reuses the established full/sparse provenance oracle. `native`
builds one bounded dynamic-index 1024-byte stack fixture. `loader-build`
replaces only the canonical verification loader under the image lock;
`control` checks the fixture through the real registered service, stock
verifier, native installation and XDP/TC TEST_RUN client. These are functional
regressions, without timing or a benchmark change. All actual results remain
pending until their raw logs are collected. ARM representation, application
coverage, and kernel selftest coverage remain separate work.

Host oracle passed after source commit `296aa08566`: full and sparse modes
each covered all 72 tag/alias/partial-write/release/replant cases under UBSan.
`host-passed/commands.json` preserves every compiler/run command and output;
`result.json` identifies the exact header hash. This checks the shared C
semantics, not the map-backed B's stock acceptance or real application coverage.

The first real stack fixture reached stock acceptance on kernel `7647a62dea39`: B used stack depth `8+0`, processed 323 instructions and received a passing verifier verdict. Its subsequent native link failed because the fixture guest lacked the packaged LTO compiler path. `control-first-failure/` retains the service capture and both stage logs. The retry provisions that path as a guest-local symlink to the canonical compiler. XDP/TC execution remains pending.

The corrected fixture completed both XDP and TC: each B passed the stock verifier, each request installed original native P, and each TEST_RUN returned the required value 2. `control-passed/` preserves both full service captures, stage verdicts, verifier logs and client output. This is the bounded 1024-byte stack regression; six-application coverage remains separate.
