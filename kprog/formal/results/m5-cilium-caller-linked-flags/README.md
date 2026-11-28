# Linked flag callbacks

Original four flag declarations, source equalities, continuation and memory-only
Store/store are reused. Mature generic flag_call_body and flag_return_body are
instantiated with the actual linked environment and callee. Each callback keeps
its actual linked external trace and supplied heap before its real byte store.
No old-world execution witness or provider trace is transported.
