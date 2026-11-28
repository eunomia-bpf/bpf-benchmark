# Linked context GPR writes

The actual GPR composite binding is reused from the checked linked declaration
layout. Its pointer field offset is checked in that same linked environment.
Original three source rows, Storage, allocation bindings and separation are
reused. Actual linked evaluation/casts/assignments and permission-derived stores
set R0.ptr to the retained context pointer, R30.tag to 10 and R0.tag to 1.
The three real stores compose nine internal steps, retaining all other blocks,
caller frame, access map and allocation frontier. No old-world execution is used.

The first direct check reached the default recursion limit during concrete
layout reduction and exposed an allocator-size rewrite mismatch. Full source,
log and receipt are retained. Stage two proves the union pointer offset with an
abstract composite map, then applies it to the actual linked environment. Write
permissions use the original allocation size already proved equal to the linked
allocation; actual expression and assignment semantics stay in the linked world.
Proof limits and execution premises are unchanged.

The second check left only recursion in expanding the imported composite getter.
Its full failure is also retained. Stage three kernel-checks the original three
composite members as a closed fact, then rewrites that fact before the abstract-map
field proof. Actual linked lookup, allocation rights, execution and limits remain
unchanged; no global-environment equality or semantic execution is transported.
