# Arm64 Tetragon frame candidate result

Tetragon retained acceptance: 0/16 before, 0/16 after. Representatives: 0/2 before, 0/2 after. Zero claims, zero loads, zero new checker verdicts, zero production changes landed.

## Completed candidate assessment

Generation at 210bee183de2ac41c093ef33e4529aff34c422a7 completed with exit status 0 for post-BZEDvA and post-JJoagQ. Both generation records have matching start/end source commits and empty start/end diffs. This commit includes packed candidate b5c33d8399f33066ef2cafbfe36ef455018c5ce7 and the spill-copy recomputation change.

Both frames measure 680 B, rounded to 704 B, with zero subprogram calls. bsame.py reports each object identical to its atetframe23 packed predecessor and different from its atetframe20 retained master baseline. The comparisons and object paths are in audit.json. No object was loaded because each frame exceeds 512 B. These are static measurements, not new checker verdicts.

The generation artifacts contain no recomputed_frame_values group. The recomputation change therefore gives zero bytecode or frame reduction for these representatives. The packed source remains the next starting point.

## Measured contributor

Because the executable objects are identical, the retained bytecode liveness evidence applies directly: post-BZEDvA has 644 directly live frame bytes at B138986; post-JJoagQ has 640 at B179530. The analysis checked its dataflow equations at 498138 and 496200 instructions respectively. These live sets exceed 512 B by 132 and 128 B. Frame allocation must eliminate stored values as well as pack storage to fit those measured live sets.

The largest recorded root groups each occupy seven distinct destination slots. post-BZEDvA root -144 has representative store B11131, copied from root load B11130. post-JJoagQ root -184 has representative store B6391, derived from root load B6381 with constant offset 240. audit.json retains the root groups and seven-instruction windows at the live peaks and representative stores. The full retained liveness analysis remains in /workspaces/kprog-raw/atetframe24/candidate23-analysis/.

## Saved state

wt.sh drop atetframe24 saved the commits and removed its worktree: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe24-20261205T161208Z. No generation or guest job remains running. No load reservation is outstanding. The other fourteen cohort requests retain their recorded status.
