Production candidate: e4daed7617 Forward per-CPU map fields across disjoint native effects.
03447be4a3 Initialize native decoder imports before field forwarding tests.
b607b73a01 Keep offset map handles outside field provenance.
850dd43a4e Check field aliases across distinct and repeated map lookups.
Restored candidates: cd0491f5d5 (b9590b2bce), 3c789aa4a8 (6702bf71c9), 8b53da46d2 (c06b96b5be). No landing yet.
Implemented exact object/offset forwarding: P0x45b/P0x599 stores feed P0x58e/P0x624; native stores and flags are kept. Thirteen focused tests pass. Forwarding and rendered blocks are recorded in the receipt.
Tetragon retained before/after: 0/14 -> 0/14. Representatives: 0/2 -> 0/2. Candidate verdicts pending. Other applications outside scope.
Pipeline PID 1192756; expected finish approximately 2026-12-07T05:55Z. Generation alone has the 6 GB limit. First generation (162.0 s) was archived when the source manifest changed; its normal retry is active. The rendered program is unchanged by the offset guard. Each attempt keeps its source_identity_history.
Outputs: /workspaces/kprog-raw/xtetlimit158/generation.exit, pipeline.exit, loader.pids, candidate2-load-results-post-13aOPX.json and candidate2-load-results-post-1O5BCt.json. Driver compares retained B, claims changed B, loads reserved B once, adds verdicts and writes vlog summaries.
Exact next step: inspect outputs, run /workspaces/kprog-raw/xtetlimit158/frames2.py, resolve busy matches by read-only lookup, and record each first refusal with its native instruction. If a representative gains, generate the other twelve still-refused requests and compare/claim/load changed B once before wt.sh land xtetlimit158. Otherwise record the new measured count/cursor cause and wt.sh drop xtetlimit158; continue the callback relation at that instruction.
Retain /var/tmp/kprog-worktrees/kprog-xtetlimit158 while its jobs run; deadline 2026-12-07T08:35:16Z. Remove compiler scratch after completion. No external blocker. Receipt kprog/results/verify-tasks/xtetlimit158/README.md.
At handoff post-13aOPX is generated: frame 496 bytes, 69,679 instruction slots. The second representative is generating; first-load stage follows automatically.
