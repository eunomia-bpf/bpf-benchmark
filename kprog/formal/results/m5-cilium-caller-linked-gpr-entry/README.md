# Linked entry through GPR initialization

One actual linked entry, its two context callbacks, CB and default stores,
and all 31 original GPR stages execute once on the same source heap.
The full trace, initialized GPR words/tags, both ABI pointers, all CB/default
observations, source temporaries and caller frame remain attached to that
execution at the original table-initialization boundary.

Original source selectors, memory-only storage/frame facts and existing
public interfaces remain unchanged. Actual linked context and kind-6
availability/effect contracts stay explicit. Later tables, flags, vectors,
headers and native/global correspondence remain open.
