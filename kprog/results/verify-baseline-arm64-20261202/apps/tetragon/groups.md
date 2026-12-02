# Verify-separate groups

| App | Accepted / requests with P | B generation failed | no P | Run verdict accepted (same requests) |
|---|---:|---:|---:|---:|
| tetragon | 49 / 114 | 0 | 1 | 49 |
| total | 49 / 114 | 0 | 1 | 49 |

## Refusal groups by verifier error line

- 33 x `invalid write to stack RN off=-N size=N` (tetragon 33)
  - example tetragon `generic_kprobe_process_event` (arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR): B instruction `0: (7b) *(u64 *)(r10 -592) = r1`
- 16 x `math between map_value pointer and register with unbounded min value is not allowed` (tetragon 16)
  - example tetragon `generic_kprobe_actions` (arm64_qemu_corpus_19700101_000003_665543-post-3zovZd): B instruction `5181: (0f) r1 += r3`
- 16 x `The sequence of N jumps is too complex.` (tetragon 16)
  - example tetragon `generic_kprobe_process_filter` (arm64_qemu_corpus_19700101_000003_665543-post-5sOQk2): B instruction `3914: (15) if r1 == 0xd0 goto pc+1`
