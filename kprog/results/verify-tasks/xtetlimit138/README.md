# Tetragon full-run regional analysis

xtetlimit138: full-run cause and native iteration bound recorded; selected candidate pipeline running at 2026-12-07T00:16:09Z.

Production commits (not landed):
93bb9e82f2 Recover retained lowering for full-run regional analysis. Saved and dropped after source identity checks.
43db813b16 Use proved induction range for packed Boolean lane index. Current task worktree; one changed lane expression beyond the retained chain (9 production paths including freeze evidence, 2,299 insertions/54 deletions versus master).
Receipt a3ab137363 records the initial capture launch; this receipt completes its analysis.

Full-run diagnostic of retained 48fdbf2649 B completed 2026-12-07T00:12:21Z: refused at processing limit, 16,777,217 processed instructions, first refusal B22589/P0x20c6, frame 496 B. Counters sum exactly to the processed count; zero read failures and zero out-of-range indices. The indexed verdict stays unchanged. No ordinary retained-B load was made.

Largest mapped 64-byte P regions, xtetlimit131 -> this capture:
P0x1d00: 2,723,901 (16.2357%) -> 1,981,236 (11.8091%), -742,665 visits/-4.4266 percentage points.
P0x20c0: 1,517,616 (9.0457%) -> 1,772,232 (10.5633%), +254,616 visits/+1.5176 percentage points.
P0x2100: 2,248,776 (13.4037%) -> 1,089,328 (6.4929%), -1,159,448 visits/-6.9108 percentage points.
Unmapped records: 4,091,129 visits (24.3850%). Complete 64/256-byte comparisons and counter evidence are retained.

The leading native region belongs to P's own predicate loop. P0x1639 loads a DWORD element count; P0x1650/1653/1658 cap it at four, P0x1679/167b skip zero, P0x16ae..16b7 compute the capped last index, P0x16d5 forms a 4..16-byte bound, P0x16dd initializes RBX=0, and P0x1d34 advances it by four before P0x1d38/1d3b test termination. Thus P selects min(count,4) iterations. Exact instruction evidence is in native-loop-evidence.json; the compiler preserves that count.

P0x1d30 publication accounts for 852,960 visits inside the leading region. The selected change removes the redundant modulo-four lane reduction: the existing closed-lifetime proof already requires RBX in {0,4,8,12}. Intended removal: exactly 85,296 visits, one per retained B21575 visit. That lane-expression BTF line is automatically grouped as unmapped; no records were reassigned in the region totals. Measured savings from the new candidate await generation. Scalar/map-value recovery and all native iterations are retained.

Checks pass: 14 CFG guards, 500 CFG model cases, 2,048 representation comparisons, 128 lane assignments, actual native rendering, and exact induction proof gate. Eight native-count boundary values reconstruct the native loop bound.

Counts: Tetragon retained landed acceptance 0/14 -> 0/14; named representatives 0/2 -> 0/2 pending new verdicts. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0 named requests. No gain, no generation of the other twelve, no landing.

Background PID 718600 runs /workspaces/kprog-raw/xtetlimit138/complete.sh; expected completion about 2026-12-07T00:19Z. It generates both named requests with the generation-only 6 GiB limit, compares each against retained 48fdbf2649 with bsame.py, claims each changed B, skips retained/busy keys, loads each reserved B once outside that limit, and adds its verdict. Outputs: candidate-generation.exit, candidate-gen/*/gen.json, candidate-frames.json, candidate-load-results-post-*.json, post-*-comparison.txt, post-*-claim.json, post-*-vlog.txt and completed.utc. The diagnostic PID has ended. This session ends with only the candidate pipeline running.

Active worktree /var/tmp/kprog-worktrees/kprog-xtetlimit138 holds committed 43db813b16; keep it while the pipeline reads it and dispose of it within its three-hour TTL. The first recovery worktree is saved at /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit138-20261207T001219Z. Raw evidence remains under /workspaces/kprog-raw/xtetlimit138/; full state capture is compressed.

Exact next step: inspect completed.utc, candidate-generation.exit and both candidate-load-results-post-*.json. If finished, summarize post-*-vlog.txt and generated frame/instruction counts, preserving every indexed verdict. If a process failed, read only its short error and resume the unfinished step; never repeat a retained load. A named gain enables generating the other twelve and wt.sh land; otherwise save/drop the worktree, remove only compiler scratch under /var/tmp/kprog-tmp/xtetlimit138, and commit the final verdict receipt. The selected candidate must keep its own verdict beside retained 48fdbf2649.

Blocker: the retained B reaches the processing limit. New candidate generation/verdicts are running; no external blocker.
