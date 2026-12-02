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

Production changes in this task: zero.

## Verification checkpoint

The checkpoint at 2026-12-02 12:03 UTC contains 313 separate stock-verifier
loads, using kprog/verify and the real inner-map shapes from the baseline.
The B generation inputs match the source manifest of
1cbbca8a29dba8246529a51837f8a8177e5769ec.
The packet-bounds compiler used for this checkpoint has SHA-256
a88dada8d3d0be4d53d2f05503920b6b3d4a0163d4265ca1c25941012b776c00.
The baseline is 13fc4267d6.

The before and after columns count accepted programs among the same checked
requests. The checked column gives coverage of every recorded P.

| Application | Before accepted | After accepted | Checked / P | Pending |
|---|---:|---:|---:|---:|
| OTel | 2 | 6 | 14 / 14 | 0 |
| Tracee | 17 | 17 | 151 / 167 | 16 |
| Tetragon | 17 | 17 | 76 / 117 | 41 |
| BCC | 19 | 20 | 25 / 25 | 0 |
| Cilium | 33 | 33 | 46 / 64 | 18 |
| Katran | 0 | 0 | 1 / 1 | 0 |
| Total | 88 | 93 | 313 / 388 | 75 |

Accepted-to-refused transitions in the checked requests: zero.
coverage.tsv records all 388 requests with P and the three baseline requests
without P. Pending generation is a separate status.

The original map-offset group has 42 newly generated and separately loaded
programs: OTel 5/5 and Tracee 37/53; Tetragon 0/36 is unmeasured in this
refresh. All 42 checked programs have zero unbounded-min refusals. Four OTel
programs are accepted. target-programs.tsv records their current errors and
shows equality with the retained B executable sections and canonical P
objects for all 42. The earlier 94-program counts remain in the first table.

objects.tsv binds every checked B and proof object to its input hashes and
producer. Every reused B has the expected service cache key for the P bytes,
entry, normalized metadata, and source manifest. The native-link binary used
has SHA-256
a3b5abbfa5a7d7b47b6dabf21b5c2efaa27fe7677e681ab696f384ff1e672ef0.
The retained whole-word spill pass equals the current pass. A missing proof
object was recreated for 113 distinct retained inputs with the generator's
ordinary native-link proof command. The reconstruction check matches a
freshly generated proof object. The commands and hashes are in
verification-raw.tar.gz.

## Shared generator dependency

blocker.json records exclusive lock holder PID 137964 running
/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall8/production-otel.sh
in its all-generation phase: 56 of 290 distinct inputs had completed.
PID 141397, vfscalar11/trial.sh, was queued behind it.

The five queued or waiting process groups owned by this task were withdrawn,
and this task's generator.want.vfmin5 marker was removed. The existing
writers continue running. The remaining 75 program checks need 42 distinct
generation inputs, listed in pending-generation.tsv. Of these, 23 distinct
inputs belong to the original group and cover its remaining 52 requests;
pending-target-generation.tsv records them.

The next step is to resume these pending generation requests when the shared
generator window is available, then load the 75 programs with kprog/verify.
The raw checkpoint is /workspaces/kprog-raw/verify-fix-min-20261202/vfmin5.
