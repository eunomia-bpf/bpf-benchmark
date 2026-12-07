xsweeprest10: private snapshot lifetimes and register placement

Tracee named cohort retained acceptances: 0/3 -> 0/3. post-MtIuQx,
post-NJvQpp and post-cFmuAG remain 0/1 each. No production change landed.

Candidate c0127648d1 contains predecessor 906ebb3f08, late private-web splitting,
physical-register liveness, and branch-local snapshot retention with backing
stores retained. Eighteen focused unit tests pass. The candidate follows the
State Model's mapping of native registers to BPF registers or stack slots.

Cached-MIR instruction diagnostics, using xsweeprest7's retained intermediate
whose executable B matched 906ebb3f08 in xsweeprest9:
- Splitting slot 662 separates 121 stores into its retained cell plus 41 cells.
  Splitting slot 682 separates two stores into two cells. Repacking after each
  split measures [552,0] frame bytes, versus retained [544,0]; 552 rounds to a
  576-byte chain. Branch-local retention also measures [552,0]. These are
  compiler-layout diagnostics, separate from the pending full generation.
- The targeted helper snapshot's split cell is 845. The final diagnostic pass
  serves eight reloads, including cell 845 at bb.806:4 in R8, but serves neither
  bb.25:8 (native 0x315) nor bb.26:8 (native 0x33c).
- At bb.15:76, original R7 is live along edge 15 -> 514 and is read at bb.514:6
  before any definition. R8 and R9 also carry old values; R6 is available at the
  capture but is redefined before the targeted reloads. bb.16 has predecessors
  15, 872, 873, 888 and 893, so a capture in bb.16 is not dominated by the store.
  The current candidate only defers captures to unique-predecessor successors.
  Incoming cache states at bb.25 do not establish one common register holder.
- Slot 682's first lifetime is the single original entry-stack numeric input,
  with 41 reloads. Native RSP equals entry RSP minus 360 after the prologue;
  no native register separately holds the entry base. Its second lifetime has
  the 16 recorded reaching R7 definitions from xsweeprest9, rather than one
  fixed native holder. Original snapshots and memory observations remain.

One initial generation was interrupted after the candidate source changed,
before any completed B or checker load, and restarted at fixed c0127648d1.
Initial MIR diagnostics reported seven undefined physical R0 sources; the
source-liveness correction is included in c0127648d1 and the final cached-MIR
backend invocation succeeds. Diagnostic stage filenames were reused during
corrections; error excerpts and stage summaries remain in this receipt and
the session transcript. No checker verdict is inferred from these diagnostics.

Background generation: PID 2017127, started 2026-12-07T21:00Z, expected around
21:15Z. Log: /workspaces/kprog-raw/xsweeprest10/pipeline.log. Output:
/workspaces/kprog-raw/xsweeprest10/gen/ and candidate-result.json. The pipeline
compares with xsweeprest8's retained B using bsame.py's printed word, records
frames, and uses claim/lookup/add before one changed-B load when the rounded
chain fits 512 bytes. Generation alone has the 6 GB limit; loads do not.
No post-NJvQpp or post-cFmuAG generation is scheduled before acceptance.

Exact next step: read generation-complete.json and candidate-result.json when
PID 2017127 ends; retain the comparison and frame result and any indexed load
verdict. If the candidate is still above 512 bytes, preserve it and drop this
worktree with wt.sh. The next lowering experiment is an edge-specific capture
on 15 -> 16, preserving the old R7 on 15 -> 514 and reconciling the other bb.16
predecessors and later bb.25 incoming holders; do not place an unconditional
capture in bb.15 or bb.16. Keep slot 682's original numeric input identity.
If accepted, generate only post-NJvQpp and post-cFmuAG, compare and claim each
changed fitting B, and land when the named requests gain.

Worktree: /var/tmp/kprog-worktrees/kprog-xsweeprest10, created around 20:41Z;
finish, land or save/drop before 23:10Z (operator limit is three hours).
Blocker to completing the load step now: final generation is still running.
