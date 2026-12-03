# Tetragon process-event instruction correspondence

Analysis source: e9d0bfd40b5b840144b41f04541f06d8fba139a6.
The 14 named `generic_kprobe_process_event` requests have native SHA-256
`e0a31a30dfc9949ea729222ee34267ba1b98a74ad7c79fab3a01379040768d0d`.
`programs.tsv` records each input, metadata hash, retained B hash, retained
verdict and verifier-log hash, generator revision and verification revision.
`evidence.json` retains the instruction windows and current helper contract.

| Application / scope | Before accepted | After retained accepted | Requests |
|---|---:|---:|---:|
| Tetragon named process-event programs | 0 | 0 | 14 |

These counts reuse the e38ac0620c generation and its recorded per-program
loads, with verification revision 270188eed92fbcc3152e253a90ba61b86371f2b1.
Each retained first error is `invalid write to stack R10 off=-696 size=8`.
This task generated zero B objects and performed zero verifier loads.
The whole-application reference at e38ac0620c remains 35 accepted / 117,
as recorded by vfscalar21; this task adds no whole-application measurement.

The selection byte is initialized to zero at P's kprobe-section PC 0x43f,
tested at 0x4a6, and branches toward the sleeping helper at 0x4ae.
Its entry-relative address is -176. The copy and probe-read output address
is -88 with length 8, so the output interval [-88,-80) leaves the selection
byte untouched. The current source render retains 57 auxiliary cells,
including selection-byte cell 39. This render is a source diagnostic.
The sleeping call's presence alone establishes no reachable sleeping call.

All 14 P objects also contain a separate stock-helper type limitation.
After the buffer_heap_map lookup at 0xa2d and its nonnull branch at 0xa35,
P calls bpf_get_current_task at 0xa3a, adds 0xd50 at 0xa3f, tests the sign
at 0xa4a and 0xa4f, and directly reads eight bytes at 0xa51.
The current kernel's bpf_get_current_task_proto returns RET_INTEGER.
The translator's helper macro correspondingly keeps a scalar result.
A sign test retains a scalar range; it supplies no pointer provenance for
that direct read. P therefore contains a P-side type limitation under this
stock helper contract. The ordinary recovery arm retains a successful
memory-read arm; exception recovery supplies no pointer type either.
This is native-instruction and helper-contract evidence. The measured
first refusal remains the earlier generated B stack write at -696.

P stays frozen and the helper contract stays unchanged. The task ends with
the P-side limitation recorded per program. The selection-byte/helper-output
translation and B auxiliary-frame work remain separate follow-up work;
new B after such a change can establish the next verifier diagnostic.
Raw records: `/workspaces/kprog-raw/xsleepflag/`.
