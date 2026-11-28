# Linked helper ABI base assignment

Original source and memory-only Storage are reused. Actual linked address-of,
assignment and permission-derived concrete store copy the real allocated ABI
pointer in three internal steps. No address oracle or old-world execution is used.
Other blocks, caller frame, permissions and allocation frontier are preserved.
