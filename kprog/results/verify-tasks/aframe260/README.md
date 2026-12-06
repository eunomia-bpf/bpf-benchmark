# Native table-length record for seven arm64 requests

The native program admits the recorded copy extent under its declared map schema. This step records a native semantic cause beside the existing refusals. It makes no production change. It generates no B and performs no load; all seven retained B verdicts remain refused at source and verification commit d7844ef4468f18f074776998da6181850ad20e7b.

## Evidence

All seven requests have the same captured native object hash. Its `type_size_table` symbol contains sixteen u32 values `[0,4,4,8,8,2,1,8,0,8,0,0,0,2,88,0]`. These bytes equal the captured metadata's global table. Entry 14 is `CRED_T`; native DWARF independently gives `sizeof(struct cred) = 88`. Native DWARF gives task_info size 200, syscall_data at 104, its args at 8, and six 8-byte arguments. Argument slot 5 therefore starts at 104 + 8 + 40 = 152.

The sixth argument's type is selected by the native `ubfx ... #40, #8`. For type 14, neither the pointer mask 0xa880 nor the value mask 0x177e selects it. The pointer retains the address of the argument slot, and the default switch branch retains the table length 88. The native size guard permits lengths 1 through 110. With available output-buffer space and a kernel map-value address, the native direct-copy branch executes the same 8-byte loop as the retained refusal. The loop starts at offset 0 and advances by 8 while the previous offset plus 16 is at most the selected length. For length 88 it reads offsets 0 through 80. Its read at offset 48 is thus at map offset 152 + 48 = 200, width 8, beyond the declared 200-byte value.

This is a static path through P under the declared map-value types. It does not assert that the captured workload selected this field type. `event_config_t.field_types` is a u64 in the event-configuration map, copied into the event without a narrower type/length contract (vendor/bpf/tracee/pkg/ebpf/c/types.h:454; maps.h:665; common/context.h:202). The serialization code admits CRED_T through its default case (common/buffer.h:574, 593, 620, 660). The syscall return path passes the map-resident syscall arguments (common/probes.h:209). Earlier argument types can be NONE_T; the existing program-admission, policy and buffer-space guards must pass. No source invariant limiting this default copy to the remaining argument/map extent is present in these instructions or map definitions.

`native-records.json` binds each statement to the captured native ELF hash, metadata hash, exact table bytes, native entry offsets, instruction windows and retained B/log/index key. Every selected native instruction window is byte-identical between the original captured entry and its linked native proof. Native layouts were extracted from their shared captured object. The full seven native disassemblies and extracted layouts remain under /workspaces/kprog-raw/aframe260/. `analyze_native.py` extracts and checks the object facts and loop arithmetic; its completed output is in analysis.log.

| Requests | Native read | Retained first refusal | Processed | Stack |
| --- | --- | --- | --- | --- |
| post-5BycZy, post-7Qnv2s, post-Fa3tiZ, post-NgKbN3, post-XNsb6b, post-hy9rXv | P0x1f80 | B14771 | 7647 each | 384 B |
| post-zxouP5 | P0x1e44 | B15129 | 7743 | 360 B |

The full request prefix is arm64_qemu_corpus_19700101_000002_713901. The processed and stack numbers above are retained aframe253 observations collected in aframe255/aframe258, not new runs. That receipt's earlier B verdicts remain alongside these records.

## Result and continuation

Assigned snapshot counts: Tracee 140/169 -> 140/169; arm64 total 264/349 -> 264/349; named group 0/7 -> 0/7. Other applications retain their existing census counts. There is no changed B, so no bsame comparison or new index claim is required. No production commit, freeze opening or task worktree is needed for this records-only outcome.

The bounded source-invariant step is complete: retain these native semantic refusals. The next coordinator step is to carry these seven native records into the verification census, keeping their existing B identities and verdicts. There is no compiler correction supported by this path analysis. Any future narrower configuration contract must come from independent source evidence. No background jobs or transport blockers remain.
