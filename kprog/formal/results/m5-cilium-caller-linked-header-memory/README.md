# Actual linked header pointer stores

The original memory-only Store/store and typed access/cast facts are reused.
Actual linked source/lvalue evaluation and CompCert assignment execute each
original row using the same permission-derived concrete pointer store. Each
three-step visit retains the same readback, other fields/blocks and caller frame.
