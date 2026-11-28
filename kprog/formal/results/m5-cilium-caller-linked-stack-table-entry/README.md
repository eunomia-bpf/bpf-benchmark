# Reached private stack through linked table initialization

`Arm64CiliumCallerLinkedStackTableEntry.entry` extends the same context-stack
witness through all 62 original pointer-table stores. It uses the accepted
actual linked initializer execution, its two real table run/store resources,
and its frame for blocks outside the two allocated tables.

The original stack identifier is checked to differ from both table names.
The existing allocated-local separation theorem therefore identifies its
block as outside both tables. Every stack load still equals the corresponding
load in the second context callback's supplied heap. Freeable permission for
the original 32-byte allocation follows from the retained access map.

All prior GPR, table, ABI, CB, and default reads, the complete context witness,
exact traces and temporaries, caller frame, access map, and frontier remain
part of the same execution. No adapter or GPR outcome contract changes;
there is no new purity or original-uninitialized-byte assumption. The old
entry APIs remain unchanged.

Flags, vectors, and the remaining caller prefix, native stack mapping and
alias coverage, loaded text and globals, whole-state refinement, and O1/O2/O4
recount remain subsequent M5 work. M6 follows M5. This is a captured Clight
proof with no claim about a regenerated runtime image.

Complete validation logs are compressed beside `validation.json` and
`Query.lean`. Exact source, uncompressed raw logs, receipts, and publication
records remain under `/workspaces/kprog-raw/formal/m5-cneg/20261122T123023Z`.
`previous-publication-repair.json` records the preceding step's audit filename
repair without re-executing any proof or deleting raw evidence.
