# Captured x86 helper and tail-call counterparts

Static sites and physical region bytes only; unresolved targets stay in the JSON.

| App / image | JIT direct tail sites / B | Native indirect tail sites / B | JIT current-task/CPU sites / B | Native current-task/CPU sites / B |
|---|---:|---:|---:|---:|
| otelcol-ebpf-profiler/profiling / 4ac11a36f634 | 1 / 43 | 1 / 89 | 1 / 20 | 1 / 19 |
| bcc/set / 4ac11a36f634 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| cilium/agent / 4ac11a36f634 | 3 / 123 | 2 / 156 | 0 / 0 | 0 / 0 |
| tracee/monitor / 4ac11a36f634 | 0 / 0 | 1 / 74 | 1 / 20 | 1 / 19 |
| katran / 4ac11a36f634 | 0 / 0 | 0 / 0 | 2 / 38 | 2 / 38 |
| tetragon/observer / 518695727325 | 1 / 43 | 1 / 89 | 7 / 140 | 7 / 133 |
