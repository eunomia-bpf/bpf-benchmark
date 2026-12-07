atetframe346: native paired stack coordinates implemented; validation running.

Production candidate, committed and unlanded:
- c69067191d760668e1847c21902937bbf5f471e5 Preserve native paired stack coordinates in pointer saves and restores.
Restores 5dba897a9a and 51a41c9668 prerequisites on current master, keeps the native outer word-carry increment and NZCV, and specializes each paired memory operation at its finite source SP coordinates. The original operation remains the default. All loads and stores keep their native registers, offsets and widths. Thirteen focused selector, restore-decode and induction tests pass.

Native trace: P0x1528 STP x20,x19,[sp,#64] saves X19 at [sp,#72]; P0x1894 LDP restores the same 64-bit word. The retained log loads X19's filter_map pointer from fp-200 at B42169 and saves its typed representative to fp-104 at B42218. The tag insertion at B42231 has shift in {4,12}; the restore reads architectural bytes at B34730 and stores a scalar to fp-200 at B33641. B39014 restores that scalar before P0x4d0. P0x9cc/P0xa2c separately save/restore x30,x19 at [sp,#16]/[sp,#24]. Current master uses a 288-byte native arena; the retained B uses 352 bytes, so each coordinate belongs to its generating commit. Detailed evidence is in instruction-evidence.json and save-restore-log.json.

Retained B at 51a41c9668 remains refused at B39020/P0x4d0 after 15,027 processed instructions, frame 440 B, rounded chain 448 B. Retained B at 18e757ef06 remains refused at B63522/P0x1b30 after 16,519,241 processed instructions and 65,537 jumps. The new candidate has no verdict yet.

Named accepted/total before -> currently recorded after, by application: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Full application counts belong to the census.

Generation PID 1749087; continuation pipeline PID 1749359. Raw output: /workspaces/kprog-raw/atetframe346/. Generation is expected to take about 323 seconds from predecessor duration. The pipeline compares against the retained 51a41c9668 B using bsame.py, records frames, claims only different eligible B, submits one 16 GiB Spark guest load on reserved, then collects and indexes its verdict. Same, retained and busy stop before any load. A rounded chain above 512 B stays unloaded. Transfer port 54346; current pod 10.42.1.20. Relay request, once submitted: coordinator/spark-relay/req/atetframe346-1.sh.

Exact next step: read /workspaces/kprog-raw/atetframe346/finish-status.json and its candidate-frame.json, candidate-bsame.txt, claim.rc, load-results.json, instruction-evidence.json and vlog.txt. On acceptance, run wt.sh land atetframe346 and commit the final receipt. On refusal, record the new first endpoint next to the retained endpoints and run wt.sh drop atetframe346. On generation/frame error, record it and save/drop the candidate. Keep the worktree under 3 hours; do not repeat a claimed or completed load.

Blocker: validation output is pending; no external blocker. No production change has landed.

Receipt commit: c0939cf53df5d9df1aa76e26c80287ec0489b1de Record paired stack pointer lowering and pending validation.
