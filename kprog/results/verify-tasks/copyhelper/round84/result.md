Copy/fill lowering and state evidence, round 84

Candidate 8dd8b1637b59f1f8715ae7033d623d9f859ce1a4, Lower guarded qword-copy induction through numeric iteration, is committed in /var/tmp/kprog-worktrees/kprog-copyhelper84. The eight predecessor commits were restored first; candidate-commits.txt lists their current hashes. No production change has landed.

The existing diagnostic driver and analysis both exited 0. Their full-state.log is already compressed; this session made no new diagnostic capture and did not rerun analyze.py. The captured suffix has 548,385 instruction visits over 1,649 distinct instructions. Its hottest B582675 and the selected P0x463d byte-load instructions each have 4,095 visits. Every selected BTF source line matches reconstructed C exactly; the P mapping denotes the preceding native-instruction comment.

At B582675 and B582696, R6 takes 2,048 distinct even offsets, 0 through 4,094; R3 shares those offsets at B582696. B582697 reloads fp-392 into R1 with 2,048 scalar identities. All those identities share the same negative-signed scalar interval (unsigned minimum 0x8000000000000000); identity variation alone is not a different interval. At B582698 the offset addition creates 2,048 distinct R3 intervals. The qword loop P0x458b-0x45a0 has up to 1,021 visits per captured instruction, the four-byte tail 1,024, the two-byte tail 2,048, and the byte tail 4,095. This locates the measured state multiplicity in the copy induction and its remainder paths. instruction-evidence.json and loop-evidence.json retain the values and checked mappings.

The candidate recognizes an unsigned length-at-least-eight guard, zero induction, the contiguous eight-instruction qword loop, sole back edge, and an invariant private length cell already established by x86_stack_reload_bounds. A numeric iterator produces the same ascending qword offsets; the existing decoded load recovery and ordered stores remain. The exit reconstructs both induction registers and the original final comparison operands. Host lowering keeps the original loop. Recognition matches P0x43a9, P0x458b and P0x4752 in the named requests. No helper function was added.

Focused validation: all 4,088 lengths 8..4,095 preserve the ordered memory offsets, exit index, exit counter and final comparison operands. Each recognized loop rejects an interior entry, missing invariant evidence and an altered stride. Both changed Python modules compile. The generated frame has not yet been measured; the retained B has a 504-byte frame.

The retained B at 225c923d062e9fffded89eeb79e128cadc31ae17 remains refused: processed=16,777,217, first refusal B572970, frame=504 B. Both requests share its indexed verdict. A new B keeps its own verdict beside that record.

Inherited accepted/total counts, without a new census or completed new load:

| Application/cohort | Before | After |
| --- | --- | --- |
| Named x86 Tetragon | 0/2 | 0/2 |
| copy/fill | 33/43 | 33/43 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| arm64 Tracee | 26/31 | 26/31 |
| arm64 Tetragon | 0/2 | 0/2 |

Running: pipeline PID 292933, generation PID 292936, started 2026-12-05T21:54:30Z. Expected completion approximately 22:13Z, using the prior roughly 400-second generation per request and one guest load. The driver generates both requests with this worktree's kprog/verify/gen.py, one process under 6 GB on CPUs 14-16; the guest loads run outside that limit. It compares each object against copyhelper81 with bsame.py, records executable-section stack offsets, then applies the shared index claim/add protocol separately. Same, retained and busy results stop before loading; reserved grants one load. Generation identities must be clean and stable at 8dd8b1637b59f1f8715ae7033d623d9f859ce1a4. Verification source is that same commit.

Outputs: /workspaces/kprog-raw/copyhelper84/{generation.log,generation.exit,run.log,completion.json}; gen-x86/<run>-<request>/{gen.json,artifacts.json,trusted_x86.bpf.o}; <run>-<request>.{bsame.txt,frames.json,claim.txt,add.txt}; load-decisions-<request>.json; loads-<request>.results.json; loads-<request>/<run>-<request>.log.gz. No fresh claim has been made at this handoff.

Exact next step: after completion.json exists, read generation identities, frame reports, bsame results and indexed decisions; summarize each actual load with coordinator/tools/vlog.py. If a named request gains and the candidate preserves the required 504-byte frame, land with wt.sh land copyhelper84 and record the landed hash. Otherwise retain the verdicts and run wt.sh drop copyhelper84, naming its saved path and the exact next lowering correction. The worktree must be landed or saved/dropped before 2026-12-06T00:45:58Z. Remove /var/tmp/kprog-tmp/copyhelper84 after its generation and load processes finish. Only the running pipeline remains; this session ends under the no-wait rule. No timing or paper work was performed.
