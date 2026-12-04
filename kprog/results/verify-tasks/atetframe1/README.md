# Arm64 Tetragon auxiliary frame

| Application | Named requests | Accepted before | Accepted after | Retained refused |
|---|---:|---:|---:|---:|---:|
| Tetragon | 16 | 0 | 0 | 16 |

The session applied the three saved scalar-range candidates df3d607bb3, bf5b5a6717 and 1a25643059 and the lifetime candidates d0e40995c6 and 6693b8cc33. The combined production candidate is 6f4f9e77784345b5b26070706a72782b42fa9a77. It remains unlanded. Its two production files add 31 lines and remove 2 lines.

Both representatives generated successfully in one attempt: post-BZEDvA in 380.0 seconds and post-JJoagQ in 374.9 seconds. The retained atetr3 range candidate reached a 680-byte frame for each. The combined lifetime candidate reaches 672 bytes for each, with 37,348 and 38,535 direct accesses below -512 respectively. bsame.py reports different executable bytecode for both. The session made zero checker loads because both frames exceed the requested 512-byte limit. programs.tsv preserves the sixteen earlier per-request verdicts and objects; candidate-groups.tsv separates the two direct offline measurements from the fourteen prior identical-input group mappings. Application-wide counts remain the coordinator census's responsibility.

## Values at the deepest frame slot

Post-allocation MIR identifies stack slot 81 at -672, size 8, for each representative. It corresponds to pre-allocation slot 518 for post-BZEDvA and slot 513 for post-JJoagQ. Each frame has 82 allocated objects: 79 eight-byte objects, one 24-byte object and two four-byte objects.

The full-width stores at that slot preserve native X0 returned by bpf_map_lookup_elem on argfilter_maps. The native call sites are 0x1328 and 0x2f88 for post-BZEDvA, and 0x12d8 and 0x2f48 for post-JJoagQ. In emitted B the pointer stores are B312981 and B320909 for post-BZEDvA, and B315361 and B323739 for post-JJoagQ. frame-origins.json retains the exact slot declarations, machine stores, lookup-map operands, source locations and every direct B access at -672.

The post-JJoagQ cell also holds a private 32-bit Boolean copied from spill 499 at four control-flow sites. Backward machine-flow tracing finds 225 reaching stores at each site: 201 stores of 1 and 24 stores of 0. scalar-origins.json inside evidence.tar.gz retains their reaching definitions and contexts. Whole-slot truncation would also truncate the native pointer results stored in that cell.

## Lifetime and storage checks

Both native layouts span -288 through 0 and need 17 auxiliary representatives, with at most 17 native stack words live simultaneously. The independent lifetime check passes 4,841 clearing sites for post-BZEDvA and 4,805 for post-JJoagQ. Existing proven-scalar narrowing followed by frame reuse was evaluated on each retained pre-allocation MIR: both report zero narrowed slots and zero further reused slots. Those offline analyses produced no additional B objects or loads.

Generation records name base 348a827bb150761fd5f13754019e96d9286a61be; effective-source.json records the complete source hashes and the identical committed candidate tree. The generator's source_diff summary covers its listed architecture paths; candidate.patch also retains the shared shaping changes. Original objects, generation logs, layout records and analysis scripts remain in /workspaces/kprog-raw/atetframe1/.

The named step ends with the frame cause recorded: full-width native helper-result spills occupy the deepest slot, and the combined lifetime candidate still requires 672 bytes. result.md names the next source task.
