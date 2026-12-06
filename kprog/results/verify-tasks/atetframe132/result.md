Arm64 Tetragon frame-tag selector, 2026-12-06T07:35:27Z

The measured cause is recorded for retained B at 63536c2c35. P0x1400 saves x22 with map-value tag 6; P0x1404 saves x20 and x19 into neighboring frame cells. P0x1400 dominates the restore at P0x14b4 in the native function filter_char_buf_prefix. The direct SP-relative stores do not overlap the saved x22 cell.

B108391 reloads the neighboring tag clear-mask selector from scalar map offset 136. The checker permits zero at B108407, selecting mask -16 at B108406. B108413 independently retains insertion shift 8. B108410 clears the x22 nibble, and B108417 stores 1632 after the previous word was 102. The later load sees scalar tag zero, leading to the retained refusal at B138734 / P0x3e0 after 12,779 processed instructions. The instruction excerpts and native frame operations are attached. Indirect stores retain the existing pointer-tag analysis; no new pointer assertion is introduced.

Candidate bdd55ca9c4 retains scalar spill facts controlling branch-selected constant nibble clear masks, including MOV_ri masks. The new focused regression fails before the change; all 13 focused tests pass after it. The measured frame is 488 bytes. Native values, frame addresses and memory operations stay unchanged. The five saved predecessor commits were restored on current master before this change.

The pipeline state at receipt creation is generation. Generation runs under its own 6 GiB limit. After generation, pipeline.py compares against retained B from atetframe129 using bsame.py. An identical B keeps its verdict; a changed B is claimed once, with retained and busy claims skipping the load. A reserved B receives one stock-checker load in a 16 GiB Spark guest, outside the generation memory limit, followed by durable indexing. The pipeline checks the measured frame before any claim.

Active process IDs: generation 690768; pipeline 691082; worktree finalizer 692728. Expected output: /workspaces/kprog-raw/atetframe132/final-generate.rc, comparison.txt, claim.rc, load-results.json, pipeline-state.json and worktree-finish.json. Expected finish about 07:40 UTC. The finalizer lands an accepted candidate through wt.sh; otherwise it saves and drops the worktree. A landing conflict is recorded for the continuation. Worktree creation was about 07:24 UTC and its three-hour TTL ends about 10:24 UTC.

Named landed-source counts before -> after at receipt creation: Tetragon post-JJoagQ 0/1 -> 0/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. No new load or claim had occurred when this receipt was created. The other fourteen requests await the named request's landing condition. Whole-application counts remain the coordinator census's responsibility.

Exact next step: read pipeline-state.json and worktree-finish.json after the detached pipeline ends, commit the generated comparison and indexed verdict, and summarize the first refusal using vlog.py. If accepted and landed, proceed to the other fourteen still-refused requests. If refused, restore the saved candidate chain ending at bdd55ca9c4 in the next task and trace the newly measured first refusal. If generation or landing failed, continue from its recorded error without reloading retained B. No external blocker is established.

Candidate commits (not landed at receipt creation):
bdd55ca9c4 Retain arm64 frame tag clear-mask selector facts
bcea5494ca Keep arm64 dynamic frame indices in physical spill storage
e5ff37da81 Retain existing full-width tag components through arm64 frame packing
a79e183992 Check observed upper halves remain unchanged during selector promotion
4d958c3c92 Preserve full-width selector accesses in existing arm64 frame cells
6fc82ef751 Retain arm64 tag dependency chain alongside current loop lowering
