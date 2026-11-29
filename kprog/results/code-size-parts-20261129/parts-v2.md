# Refined measured x86 code parts

Same installed bytes as parts-v1; direct-tail and current-task/CPU regions add identified JIT counterparts.

| App / capture | Side | Total | Frame/control | Stack ops | Inline identified | Local subprograms | NOP/reserved | Remaining |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| otelcol-ebpf-profiler/profiling / 4ac11a36f634 | native | 3665 | 55 | 429 | 545 | 0 | 5 | 2631 |
| otelcol-ebpf-profiler/profiling / 4ac11a36f634 | jit | 3815 | 48 | 249 | 609 | 0 | 5 | 2904 |
| bcc/set / 4ac11a36f634 | native | 74 | 18 | 19 | 0 | 0 | 8 | 29 |
| bcc/set / 4ac11a36f634 | jit | 108 | 19 | 7 | 0 | 0 | 8 | 74 |
| cilium/agent / 4ac11a36f634 | native | 842 | 49 | 132 | 177 | 0 | 5 | 479 |
| cilium/agent / 4ac11a36f634 | jit | 1093 | 44 | 93 | 123 | 0 | 5 | 828 |
| tracee/monitor / 4ac11a36f634 | native | 237 | 38 | 15 | 102 | 0 | 5 | 77 |
| tracee/monitor / 4ac11a36f634 | jit | 269 | 40 | 15 | 82 | 0 | 5 | 127 |
| katran / 4ac11a36f634 | native | 10117 | 44 | 2265 | 1764 | 272 | 8 | 5764 |
| katran / 4ac11a36f634 | jit | 13641 | 35 | 1810 | 2324 | 776 | 8 | 8688 |
| tetragon/observer / 518695727325 | native | 13643 | 55 | 3448 | 367 | 0 | 5 | 9768 |
| tetragon/observer / 518695727325 | jit | 14942 | 48 | 2225 | 280 | 0 | 5 | 12384 |
