# Current-export proof migration and closure recount

formal77 repairs the handed-off writer-prefix kernel timeout by binding its
register and LR temporary to the current exported Clight source. It continues
through downstream producer, flag, register-read, storage, RSP, caller-entry,
table initialization/store and exit consumers. Production code delta is zero.
Every migrated module has a passing focused current-source check. The source
preservation audit records the identifier substitutions, noncomputable proof
sections and the table-store certificate construction, with the same theorem
declarations and transition counts.

`result.md` records commits, application-named source counts, terminal commands,
active processes and the exact continuation. `proof-preservation.json` contains
each changed source hash and declaration count. `application-counts.json` counts
proof source modules/declarations, including private declarations; these counts
do not assert application completeness. `checks.json` and compressed logs keep
each attempted command and outcome. The recipes retain CPUs 16-19, two Lake jobs,
single-threaded Lean elaboration and the existing 8 GiB guard.

`obligation-recount.json` retains O1/O2/O4 scoped witnesses at 4/1/1 and records
zero new complete obligations. `Query.lean` prints all six public types and
axiom closures; its successful output contains neither sorryAx nor
Lean.ofReduceBool. The source scopes remain distinct from the 149 universal
handler/dispatcher goals.

All 662 manifest-listed legacy paths remain absent, the 140 canonical C headers
remain, and all 1240 recorded frozen hashes match. Additional removals are zero.
The complete library/check closure remains open at the current-source call-frame
clear contract: the old proof requires nine volatile-tagword commands; the actual
slot-0 export has eight primitives and ordinary ulong tag-word reads/writes.
`frame-inspect.log.gz` retains that exact AST. `blockers.json` records the latest
whole-library failure list. The next step starts at X86CallFrameClearWord.lean
and X86CallFrameStages.lean, then consumes the continuing build/check pipeline.
