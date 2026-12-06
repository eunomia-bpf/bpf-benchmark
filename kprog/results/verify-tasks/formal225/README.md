XDP pointer and field proof migration

The pointer enter proof and field guard proof now unfold the current exported statement bindings. Their theorem statements and all 30 theorem names remain unchanged. Focused builds passed for the pointer, field, and native context pair modules.

The full check at 429522be347f806232bb506be17ce98cc248645f exited 2. Its first recorded obligation is error: KProgFormal/ClightRefinement/Arm64CiliumCallerXDPReaderTag.lean:327:26: Tactic `assumption` failed. The complete diagnostic list is in check-status.json; the next step and inventory are in result.md and inventory.json.

Proof edits total 4 added and 4 removed lines across two modules. Production code edits total zero lines.
