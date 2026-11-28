# Linked vector layout and callbacks

The actual linked anonymous vector composite, size and all field offsets are
kernel checked. Original vector source rows, continuation and memory-only
Storage/Store/store are reused. Mature generic vector call and return/store
semantics are instantiated with the actual linked environment and callee.
Each actual linked callback retains its exact trace and supplied heap before
the same concrete lane store. No old-world execution or outcome is transported.

The first direct check reached the default 200000-heartbeat limit while
extracting a composite with an inline existence proof. Full failed source/log
and receipt are retained. The repaired extraction reuses only original composite
data, then proves its actual linked lookup by kernel-checked definitional equality
and checks size/field offsets separately. Proof limits and premises are unchanged.
