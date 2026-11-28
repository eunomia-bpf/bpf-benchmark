# Linked SP and is_xdp initializers

The original two declarations, source equalities, locals and memory-only write
permissions are reused. Actual linked evaluation, casts and assignment steps
execute SP-zero and is_xdp-one using two concrete stores and six internal steps.
Real allocation permissions derive successful writes; other blocks, caller frame,
access map and allocation frontier remain attached to those same stores.
