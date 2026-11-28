# Linked table initialization

The original 62 rows and all source equalities, table allocations and cell
bindings are reused unchanged. Actual linked expression and assignment steps
perform all 62 pointer stores in 186 internal transitions, retaining all slots,
non-table loads, caller frame, permissions and allocation frontier.

Each final-slot resource contains its own actual linked initializer step and
same concrete store. No old-world execution resource or trace is transported.
The imported CompCert evaluator, assignment semantics and memory lemmas supply
the semantics. This proof covers the captured caller export; it makes no claim
about newly regenerated runtime artifacts or native/global completeness.
