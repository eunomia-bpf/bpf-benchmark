# Actual linked typed tail stores

The original memory-only Store/store and access/cast facts are reused with checked
linked function-pointer values. Actual linked lvalue/RHS evaluation and assignment
consume the same permission-derived stores, retaining all earlier header fields,
other tail fields/blocks, caller frame, permissions and allocation frontier.
