# Actual linked vector-pointer loop values

Evaluate the original loop lvalues and RHS directly in the actual linked environment. Reuse only pure index/offset/cast facts, the accepted actual header-array layout and the accepted actual vector layout. No old-world expression evaluation is transported.

Actual linked provider contracts remain explicit. This captured C/Clight export
is not asserted equal to current runtime artifacts. Native whole-state, loaded
text/global linkage, whole-P refinement and O1/O2/O4 recount remain open.
