# Linked vector-array null stores

Original memory-only Store/store, range permissions and assignment facts are
reused. Actual linked lvalue/RHS evaluation and assignment execute the same
concrete stores, retaining fixed fields, other lanes/blocks and caller frames.
