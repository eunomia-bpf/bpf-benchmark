# Native access classification of the map-offset group

The 94 retained per-program outcomes come from ../vfmin4, generated at
b0850a64929cce5b111f5c905b38444d384e96b5. That receipt records zero remaining
unbounded-min refusals, four accepted programs, 87 scalar memory refusals,
and three B stack-frame refusals. The following classification uses those
retained objects and logs.

| Application | Accepted | P scalar helper dereference | Map pointer preservation investigation | Raw address ancestry open | B stack frame |
|---|---:|---:|---:|---:|---:|
| OTel | 4 | 1 | 0 | 0 | 0 |
| Tracee | 0 | 40 | 0 | 10 | 3 |
| Tetragon | 0 | 2 | 34 | 0 | 0 |
| Total | 4 | 43 | 34 | 10 | 3 |

retained-classification.tsv binds every classification to its B instruction,
P instruction, and canonical P hash. retained-native-evidence.txt checks all
43 scalar helper cases against canonical P disassembly: the helper-call
relocation names bpf_get_current_task, followed by the recorded direct
memory read. The kernel prototype returns RET_INTEGER; the simulator calls
the same helper and preserves its scalar return. helper-prototypes.txt
records both definitions and their source hashes. These P-side refusals remain
recorded.

retained-map-pointer-evidence.txt gives the initial map lookup and the
retained B failure state for the four Tetragon entry functions in the
34-request pointer-preservation class. The ten raw-address cases retain open
ancestry classification. The three frame failures remain B-side records.

Production changes in this task: zero. The refreshed 94-request generation
and the 388-request per-program check are in progress under
/workspaces/kprog-raw/verify-fix-min-20261202/vfmin5.
