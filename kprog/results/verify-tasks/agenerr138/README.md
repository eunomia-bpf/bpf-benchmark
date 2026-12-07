Tracee scalar tag transfer independent of helper status

Prior pipeline agenerr137 completed. B at 70bc11267a and B at 2264282c05 compare same with the retained agenerr135 B: refused at B32029/P0x2e3c, 16,777,217 processed instructions, frame 392 B. No claim or load was repeated.

Candidate 8b30b64c18d4754e0f2ff8287c00473418bc64e9 restores the saved tag-lifetime and fixed-slot prerequisites. The P0x3540 probe_read_user call uses the runtime helper result as COPY; a nonstack source makes every destination tag scalar independently of COPY. The lowering now selects the fixed logical slots for this case, preserving native byte writes, helper calls, live tags outside the range, stack copies and the original out-of-capacity path. Differential checks passed 1,187,340 transfers; packed-tag checks passed 8,192 executions across 512 capacities.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Application totals come from the coordinator census.

Candidate saved and worktree removed; no named acceptance gained

Generation and verification source: 8b30b64c18d4754e0f2ff8287c00473418bc64e9.
Request arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz: refused; comparison different: rel .relkprobe/trusted sec kprobe/trusted; claim 1; mode one-changed-B-load; log /workspaces/kprog-raw/agenerr138/results/agenerr138-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz.

Checker summary: /workspaces/kprog-raw/agenerr138/results/agenerr138-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz	refused	B32092	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=392

Frame: {   "section_frame_bytes": {     ".text": 0,     "kprobe/trusted": 392   },   "method": "Direct R10-relative BPF memory offsets" }

Recorded 2026-12-07T03:06:12.634939+00:00. PIDs {"generate": "992413", "loadserver": "992414", "pipeline": "993275"}. Workspace address 10.42.1.20. Only generation has a 6 GiB limit; the guest has 16 GiB.
Expected outputs: /workspaces/kprog-raw/agenerr138/generate.done, records.json, static-frame.json, agenerr138-000-result.tar.gz, pipeline.done or pipeline.error. Remote directory /home/yunwei37/kprog-verify/agenerr138. Pipeline deadline: 2026-12-07T03:27:14.605251+00:00.

NEXT: Read current-instruction-evidence.json and B-mapping.json.gz; select the next faithful lowering for the measured live interval. Restore candidate 8b30b64c18d4754e0f2ff8287c00473418bc64e9 in a fresh task worktree if needed.
Blockers: none.
