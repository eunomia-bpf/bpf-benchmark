# Linked entry through context GPR setup

One actual linked entry through helper/ABI setup composes once with the three
original context GPR writes. CurrentGPR records the intended changed R0 pointer,
R0 tag and R30 tag; all other GPR observations follow the same execution.
All helper/ABI pointers, scalars, stack tags, vectors, LR, flags, pointer tables,
actual linked table initializer execution/store resources, ABI/CB/default values,
complete trace, temporaries, caller frame, permissions and frontier survive.

Original pure source, storage and observation predicates remain unchanged.
Actual linked provider contracts remain explicit. Header setup, native/global
correspondence, whole-program proof and O1/O2/O4 recount remain open. The captured
export is not asserted equal to newly regenerated runtime artifacts.
