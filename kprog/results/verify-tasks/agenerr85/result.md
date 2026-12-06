Production commits: none; f90d6ed796 remains saved and unlanded.
Tracee named cohort 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.
Retained capture: fill B18905 has five destination-offset cases, two length cases, twenty recurrent scalar intervals; fp-112/fp-120 each have three tag-word values.
All 630 + 679 selected stack-tag decodes equal SAVED_SCALAR (11); their selected tag is invariant.
P+0x4ba8 -> P+0x3214 skips the fresh w22 assignment at P+0x3210; B26056/B26059 carry fp-232 back into the common fill.
Checks: eleven retained instruction counts match; four restored production paths match f90d6ed796.
Zero generations, bsame comparisons, claims, loads or new captures. Worktree saved/dropped; no background jobs.
Next: establish static W22/W13 recurrence and liveness across the common-fill edge, select a semantics-preserving lowering change, add freeze evidence, check, commit, generate post-xKDiTz, bsame, claim/load changed B once, and land on gain.
Blocker: no operational blocker; the lowering change remains to be selected. The measured-state evidence step is complete.
