# Native and generated instruction correspondence

## Largest group: six sixth-argument copies

post-GZE1UT, post-Gx7hFK, post-ei9IjK, post-fQC7PG, post-i1uoaS and post-y674rb share the same first-refusal site. The retained B71605 reads one byte from task_info_map (value_size 200). B71597 reloads the map pointer at offset 152, B71604 adds R8=48, and B71605 reads offset 200. The BTF line record identifies the RCX <- byte [RBP+RAX] operation; native P0x1e39 is `movzx ecx,BYTE PTR [rbp+rax]` in all six current proof objects.

The immutable .native_link_rodata table at offset zero was read directly from each of the six current proof objects. Its sixteen u32 values are [0,4,4,8,8,2,1,8,0,8,0,0,0,2,88,0]. All six proof SHA-256 values match the per-program values in ../xrange7/gze-evidence.md.

P0x1be5 extracts the sixth event type byte. P0x1be8/0x1bf3 admit type 14. P0x1c0f forms task_info_map+152; the type-bit branches leave that direct map pointer in RBP. P0x1c26 reads the exact table value 88 into EBX. P0x1c35/0x1c38/0x1c3b admit that length: (88-111) modulo 2^32 = 0xffffffe9, which is at least 0xffffff92. The admitted output cursor and kernel-address sign path reach the native copy.

P0x1c97 initializes the read index to zero. P0x1ca2 reads eight bytes from [RBP+RAX]. P0x1cab/0x1cae/0x1cb1/0x1cb3/0x1cb5 advance the loop in eight-byte elements while an element fits the 88-byte copy. The seventh read has RAX=48 and reads offsets 200..207 of the 200-byte map value. The exact type-14 path therefore already lacks an object bound in P.

The current first refusal follows a different abstract path. B30478 has a length interval 48..110; B30479 narrows it to 48..55. B70696..B70706 test its low bits, and the byte read then reaches B71605. The exact table has no odd value in 48..55. This observation locates a lost table-value relation before the byte-refusal path; it is not an executed native trace and does not identify the first instruction that widened the relation. Restoring that relation would still leave the exact native 88-byte overread at P0x1ca2. No semantics-preserving transformation can justify acceptance for that native input by supplying a bound which P does not establish.

## Other P sites

| Request | Current refusing P site | Operation | Existing source evidence |
| --- | --- | --- | --- |
| post-2kO4j3 | 0x1727 | memset expansion | ../xscalarmem16/retained-diagnosis.json and producer-findings.json: an unbound UNIX socket permits a zero count before subtraction of two; no universal lower bound follows. |
| post-BGAWas | 0xf8c | memset expansion | ../xrange7/causes.md: signed upper cap after subtraction of two does not establish a nonnegative length. |
| post-ZnDwkv | 0x146c | memset expansion | ../xrange7/causes.md: the same signed-length source path. |
| post-ymB6y0 | 0x1111 | memset expansion | ../xrange7/causes.md: the same signed-length source path. |
| post-8wjan3 | 0x2194 | eight-byte destination store | ../xrange7/causes.md describes the combined cursor guard; ../xrange11/post-8wjan3.cause.md records the independent native source overread at P0x2190. Its current proof hash matches that receipt. |
| post-JnbpzZ | 0x3aa2 | source string byte load | ../xscalarmem16/retained-diagnosis.json and producer-findings.json: source base proc_info_map+280, loop bound 4095, available object suffix 88 bytes. Completed application writers preserve termination, but the recorded map contract also permits whole-value userspace updates. |
| post-jFjsww | 0x1f39 | source string byte load | ../xrange14/post-jFjsww-cause.md: task_info_map+52, source object suffix 148 bytes, loop bound 4095. |
| post-zoQSF2 | 0xfcb | source eight-byte load | ../xunbound/README.md: exe.arg_start remains an unconstrained u32; capping copy length does not bound the source offset. |

The P sites above were checked against the current sregen1 proof objects, independently of generated-source paths which no longer exist. programs.tsv records their exact native instructions. First-refusal excerpts are retained in baseline.json.gz and /workspaces/kprog-raw/xrange15/post-*-refusal.txt. No checker load was repeated for this correspondence check.
