# Linked source width call through the original store instruction

The width-helper call is resolved in the actual linked program. The same
sixteen source transitions execute its original internal function and save
its returned uchar. The original operand and SP-alignment guards add fifteen
transitions each, reaching the SP/R30 prefix with width8 derived from those
source assignments. The heap is unchanged through all forty-six transitions.

The complete source composition starts before that width call and reaches
the following original instruction statement after the provider, memory
writer, post-index and enclosing loop exits. It retains the same actual
provider trace, concrete stores and final data/payload/tag/SP observations.
It has no caller-supplied width8 premise. Current supplied access, SP, ABI,
tag slot, R30 tag and numeric tag-word resources remain explicit after the
external call. Provider existence/purity and native/global refinement are
separate obligations.

Existing width, operand-guard and SP-alignment proofs now take a generic
environment. The width-call lemma consumes real symbol/function lookup;
the other computations require no global-environment equality assumption.
Their nine original public interfaces keep their full types and delegate to
these proofs. The public query file applies each original interface at its
previous type as a compatibility check.

The first direct linked-entry check failed because its width-prefix theorem
application omitted the implicit heap argument. Stage2 supplies the existing
`before` heap explicitly; it changes no source execution, premise or proof
limit. The complete failed log, receipt and immutable source hash are retained.

The first public-query check omitted the original `open` directives in its
nine compatibility applications. Its complete query source and log are
retained. The second check restores that name-resolution context; proof
sources and the successful full build are reused unchanged. That check also
exposed a truncated expected type in the first compatibility application:
the extraction had stopped at the named argument `m := m`. The third query
restores the complete original type; both earlier query sources and logs
remain available.
