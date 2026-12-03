# arm64 Tracee native-bound diagnosis

This step compares the two retained afuncm2 stock-checker refusals with their
native proof instructions and reconstructs the simulation C at
a8c2fe635c55f494b679b134572c5abc79db359a. Production source changes: 0. Fresh generations: 0.
Fresh loads: 0. The retained B objects were inspected once and kept.

| Application and task requests | Before accepted / loaded | After retained accepted / loaded |
|---|---:|---:|
| Tracee: post-7wxpvs, post-HV0meE | 0/2 | 0/2 |

These are task-request counts from afuncm2, not a new census. The accepted
requests post-HXZjsk, post-NseALb and Cilium post-PifVKb were outside this
diagnosis; their prior acceptance records remain in afuncm3.

## post-7wxpvs: source bound present, B correlation lost

vlog.py: refused, B18283, R2 max value outside the allowed memory range,
10,704 processed, stack 392. B18229 loads u16 at map offset 32138;
B18258 copies it, B18259 shifts the copy right eight, and B18276 accepts the
shifted value <=124. B18278 adds the original u16 to event_data_map, and
B18283 writes a byte at additional offset 137. The checker retains 65535
on the original u16 and reports maximum offset 65672 against value_size 32536.

Native proof P has ldrh w8 at 0x11b8, ubfx x9,x8,#8,#24 at 0x11bc,
an independent ldr x22,[sp,#40] at 0x11c0, cmp w9,#124 at 0x11c4,
b.hi at 0x11c8, add x8,x20,x8 at 0x11cc, and the byte store at 0x11d4.
Because the source is a zero-extended halfword, this existing guard means
x8 <=31999 on the store path. Its maximum accessed offset is 32136,
within the 32536-byte value. The lost relationship is in B's scalar range.

The current generator's CMP_LSR32 selection examines only the immediately
previous instruction and requires the extraction destination to use W syntax.
Here the independent load intervenes and UBFX uses X syntax; the existing
halfword/UXTH fusion also does not match this plain ADD. Current reconstructed
C still emits the generic CMP_BRANCH for this native sequence. This is a
specific B-side range-correlation defect, with no new native guard required.

## post-HV0meE: source frame bound exceeds the available frame

vlog.py: refused, B19455, R3 min value outside the allowed memory range,
51,397 processed, stack 408. B19449 compares index with 4095, B19455 reads
arena[index+88], and the byte nonzero branch returns to the loop. Index 167
reads the final arena byte; the next iteration reads offset 256 of value_size 256.

Native proof P allocates a 256-byte frame at 0x0. At 0xc20 it forms sp+88,
sets index zero at 0xc28, compares index with 4095 at 0xc2c/0xc30,
loads a byte at 0xc38, and repeats on nonzero at 0xc48. The available frame
suffix is 168 bytes. This 4095 limit exists in P; B carries the same limit.
The immediately preceding path writes an arbitrary loaded word to sp+88
at 0xb10. No source-length guard or forced terminator for this copy was
identified in the inspected path. These instructions alone do not establish
termination before offset 256. Preserve the refusal; changing the copy limit
or inserting a terminator would change P's modeled behavior. This diagnosis
does not claim a concrete native execution beyond the frame.

## Exact next step

Create a fresh task worktree and handle post-7wxpvs's high-slice comparison
through the independent native load, retaining native instruction order and
CMP flags and the equivalent bound on the original loaded halfword. Start
with post-7wxpvs-native-window.txt, post-7wxpvs-checker-window.txt and
post-7wxpvs-current-render-window.txt in evidence.tar.gz, plus requests.tsv.
The source entry points are
kprog/arm64/micro-prog/generate_micro_sim_proofs.py (render_program, range_source)
and kprog/arm64/arm64_sim_local_bpf.h (ARM64_SIM_A64_CMP_LSR32).
Generate the resulting new B and load once; keep the existing accepted
requests' records for the coordinator census. Land only a demonstrated gain.

For post-HV0meE, the next independent investigation is the captured native
producer's string-copy contract and any dominating terminator initialization,
starting with post-HV0meE-native-window.txt and its retained native proof
object named by provenance.json. Acceptance requires an existing P fact;
the observed 4095 loop cap by itself supplies no in-frame proof.

Retained loads used verify gen.py c6db3ef927932077af2c9cbe7b9507c483d222f9,
verify_guest.py 8991e944c9c63730bac0b60e84d43ad8ffc7a415 and verify_b.cpp
270188eed92fbcc3152e253a90ba61b86371f2b1. Baseline generation source was
91594c824c2cf5005447f0d231e774d7395ae17d plus the two tag-word qualifiers
subsequently landed as e844148e79. Reconstructed source windows are labeled
current; they are not the source file used to produce retained B.
