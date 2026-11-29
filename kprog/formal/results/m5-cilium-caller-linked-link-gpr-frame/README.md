# Preserve actual GPR consumers outside R30

The actual header/table pointer chain exposes exactly the two checked loads
of each current value/tag cell. Same-result allocator frames preserve both
loads for every cell except30, with the unchanged allocation frontier.
Therefore the complete original GPR consumer Option result is preserved,
including failure, undef and pointer values. No successful cell read or
final GPR relation is assumed.

The supplied all31 current slot readbacks are actual resources already
produced by the linked entry, not an aliasing assumption. They are framed
through the same three stores. Header reads come from the accepted Result.

This is local memory/consumer preservation for the accepted LINK51 packet.
Whole CodeRegisters correspondence, SP/vector/NZCV observations, entry to
site reachability, native binding, whole-state/program refinement, recount
and M6 remain. Validation and public queries describe completed checks;
all exact sources, failures, logs and publication records remain raw.

The first attempt needed parentheses around the theorem RHS do expression;
the second needed the original private pointer-slot expression exposed
explicitly before rewriting. Complete failed logs/source hashes/receipts
are retained. No statement, resource, premise or limit changed.
