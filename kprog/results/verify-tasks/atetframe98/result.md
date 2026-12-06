Arm64 Tetragon grouped stack-release candidate: first-verdict receipt

Candidate fdadfcf6a6172cb7112eca57a3037a17e9853381 (Group arm64 stack release with typed word-copy provenance) remains saved. This step read the completed atetframe96 pipeline, compared retained objects, looked up its existing indexed verdict, and mapped the first refusal. This step generated no B, made no claim, performed no load, and landed no production change.

Request arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA, entry generic_kprobe_filter_arg, was refused at candidate fdadfcf6a6: B350, 589 instructions processed, `invalid write to stack R10 off=-536 size=8`. B350 is `*(u64 *)(r10 -536) = r0`. The stock checker recorded stack depth 192 before this refusal; the rejected store itself addresses offset -536. Both values are retained separately.

BTF.ext places B350 in the generated-source location range B348 through B350, line 507: the 32-bit load into native X23 from X22 plus 63. The native proof object has one matching instruction, P0x4c in generic_kprobe_filter_arg: `ldur w23, [x22, #0x3f]`. B350 is a compiler spill associated with this lowering location, rather than a native stack store. instruction-evidence.json preserves the decoded bytecode, adjacent BTF locations, native disassembly, object identities and checker excerpt.

bsame.py reports `different: btf rel .relkprobe/trusted sec kprobe/trusted` against the atetframe92 object. The existing claim exited 1 (reserved) in atetframe96, which loaded the changed B once and added its refused verdict at 2026-12-06T04:15:40.463668+00:00. This step's read-only vindex lookup exits 0, match true, verdict refused, task atetframe96, key 41884af4c41cbe85a138a947c88b27ac416047d724b61afb067808f479e2f561. Its B digest is 03f9668006261214ad3484de25a09ad6de6be68ae0502bbaaf8c3886eaa8e8ae. The loads used kprog/verify at c65d03ba6587a59916d4e33853e8757c12664b10.

The earlier B at c4a14e57be keeps its recorded processing-limit refusal: 16777217 instructions processed, B179560, map-lookup expansion P0x1950 in filter_char_buf_equal (atetframe93). Each verdict remains attached to its own B and source commit.

| Application / named scope | Accepted before | Accepted after |
| --- | --- | --- |
| Tetragon, post-BZEDvA | 0/1 | 0/1 |
| BCC, Cilium, Katran, OTel, Tracee | No named requests | No named requests |

The other fifteen frame-group requests were untouched because the named candidate did not gain an acceptance. These are task counts, not a refreshed application census.

Exact next step: restore saved candidate fdadfcf6a6172cb7112eca57a3037a17e9853381 in a fresh bounded wt.sh worktree. Measure entry-function stack-slot ownership and live ranges around P0x4c, then reduce the generated spill frame while preserving typed provenance and grouped release semantics. Run focused semantic checks, generate only post-BZEDvA under the generation-only 6 GiB limit, compare it with the atetframe96 retained B, and use lookup/claim/add for any eligible changed B. Land only after the named request gains; then continue with the other fifteen requests that still lack retained acceptance.

Blocker to landing: this candidate's first verdict is a stack-frame refusal at B350. The predecessor worktree was saved and dropped; its raw outputs remain at /workspaces/kprog-raw/atetframe96/. PIDs 458594 and 458830 have exited, the pipeline is complete, and no background job remains for this task. No timing, performance or paper work ran.
