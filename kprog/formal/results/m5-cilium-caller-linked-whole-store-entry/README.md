# Same linked whole entry through the first width/store continuation

The same actual linked reader-entry trace and reached resource heap feed the
existing actual width helper, operand/SP guards, preindex SP write, provider
return, cache and word/payload/tag stores, and original postindex successor.
The resulting Star starts at the original linked caller Callstate, with the
complete entry trace followed by the exact supplied provider trace.

Provider effects, access and required supplied-heap loads remain explicit.
All four real stores and final data/payload/tag/SP readbacks remain returned.
The prior paired original/linked-world theorem remains unchanged; this theorem
uses the actual linked environment throughout. This is a finite first store
prefix, without native whole-state, loaded-text/global or whole-P refinement.
The captured Clight export is not asserted equal to current runtime artifacts.

The first direct proof used `exact` for an existential with a pending
continuation goal. Stage 2 changes only that tactic to `refine`; the original
18360-byte failure log, source hash and receipt remain retained.
