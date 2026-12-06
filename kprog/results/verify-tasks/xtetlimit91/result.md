xtetlimit91: paired scalar/pointer candidate implemented and checked; verification pipeline running.

Candidates (not landed):
a4de5eb7dc Specialize proved four-lane native result stores (restores a1a674910b).
95da07d26e Preserve proved scalar tags across full native stack restores (restores a8ac3086ac).
441d4facc1 Separate pointer and scalar alternatives in a mixed saved cell (84 added / 8 removed lines, including 2 freeze rows).
f61df0da2a Bind the numeric saved-cell arm in inline handlers (9 added / 3 removed lines, including 1 freeze row).

Tetragon 0/14 -> 0/14 retained; representatives 0/2 -> 0/2 retained at this handoff. Other applications unchanged, not regenerated or loaded. The remaining twelve requests retain their verdicts.
The new representation retains the existing tag, all native bits and both alternatives. Source selection chooses saved word 17 / cell -144 at P0x1f53. Equivalence passed 9,487 cases; seven changed-premise inputs rejected selection. First generation at 441d4facc1 recorded two compile errors from missing inline numeric bindings; f61df0da2a fixes the bindings, with old generation logs retained.
First representative post-13aOPX generated at f61df0da2a in 115.3 seconds, frame 504 B, 66,538 instruction slots. bsame against xtetlimit89 says different. vindex claim exit 1 reserved the first load, now running; do not start another load for that claim. post-1O5BCt generation is running. The main pipeline compares and claims each B, skips same/retained/busy, and loads only newly reserved B once. Its generation process alone has the 6 GB limit.

Background pipeline PID 842216: /workspaces/kprog-raw/xtetlimit91/run.sh; expected completion about 2026-12-06T09:55Z.
First representative load driver PID 846355: /workspaces/kprog-raw/xtetlimit91/load_once.py post-13aOPX; expected completion about 2026-12-06T09:53Z.
Outputs: generation.log, generation.exit, gen/*/gen.json, load-results-all.json, load-results-post-13aOPX.json, post-*-comparison.txt, post-*-claim.json, post-*-add.json, post-*-vlog.txt, load-post-*/*.json and *.log.gz under /workspaces/kprog-raw/xtetlimit91/.
Worktree /var/tmp/kprog-worktrees/kprog-xtetlimit91 at f61df0da2a stays for the running jobs; created about 09:33Z, TTL before 12:33Z. Candidate commits remain in the shared object store.

Exact next step: read those completed outputs and combine the explicit post-13aOPX result with the all-request result (the latter can say busy while the earlier reserved load runs). Summarize checker logs with vlog.py, printing only verdict, processed count and first refusal B index. Do not reload any retained or already claimed B. If either named request gains, land through wt.sh land xtetlimit91, then generate and index-check only the twelve still-refused requests. If both remain refused, map the first refusal to generated-source BTF/native instruction evidence, record its measured cause, then wt.sh drop xtetlimit91 to save all four candidates and remove the worktree. Commit the completed receipt with csub/commit.sh and update both result.md destinations. Delete only this task's compiler scratch once generation/mapping finish; retain all raw evidence.
Blocker: completion of the running generation and first-load jobs; no production landing yet.
