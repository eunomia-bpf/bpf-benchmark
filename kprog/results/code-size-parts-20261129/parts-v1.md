# Measured x86 code parts

Bytes per installed program; identified inline helpers are a lower bound. See JSON for ranges and definitions.

| App / capture | Side | Total | Frame/control | Stack ops | Inline identified | Local subprograms | NOP/reserved | Remaining |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| otelcol-ebpf-profiler/profiling / 4ac11a36f634 | native | 3665 | 55 | 429 | 545 | 0 | 5 | 2631 |
| otelcol-ebpf-profiler/profiling / 4ac11a36f634 | jit | 3815 | 64 | 256 | 546 | 0 | 10 | 2939 |
| bcc/set / 4ac11a36f634 | native | 74 | 18 | 19 | 0 | 0 | 8 | 29 |
| bcc/set / 4ac11a36f634 | jit | 108 | 19 | 7 | 0 | 0 | 8 | 74 |
| cilium/agent / 4ac11a36f634 | native | 842 | 49 | 132 | 177 | 0 | 5 | 479 |
| cilium/agent / 4ac11a36f634 | jit | 1093 | 86 | 114 | 0 | 0 | 20 | 873 |
| tracee/monitor / 4ac11a36f634 | native | 237 | 38 | 15 | 102 | 0 | 5 | 77 |
| tracee/monitor / 4ac11a36f634 | jit | 269 | 40 | 15 | 62 | 0 | 5 | 147 |
| katran / 4ac11a36f634 | native | 10117 | 44 | 2265 | 1764 | 272 | 8 | 5764 |
| katran / 4ac11a36f634 | jit | 13641 | 35 | 1810 | 2286 | 776 | 8 | 8726 |
| tetragon/observer / 518695727325 | native | 13643 | 55 | 3448 | 367 | 0 | 5 | 9768 |
| tetragon/observer / 518695727325 | jit | 14942 | 64 | 2232 | 97 | 0 | 10 | 12539 |

ARM installed-code part counts: unobserved for all six apps in the retained captures. See inventory.json for hot identities and paired lengths.
