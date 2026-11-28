# Actual linked tail RHS values

Actual linked payload helper symbol addresses are checked before original memory
values are reused. Original local bindings, expression schema and casts are retained.
The actual linked stack-union layout, function symbols, local addresses, sizeof and
scalar expressions are evaluated directly, with no old-world execution transport.

The first direct check failed because the explicit imported alias list omitted
`globalName`; its full source, receipt and 705-byte log are retained.
Stage 2 adds only that alias, retaining the same statements, contracts and limits.
