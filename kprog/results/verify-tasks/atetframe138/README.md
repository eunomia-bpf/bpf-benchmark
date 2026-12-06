Arm64 Tetragon post-JJoagQ candidate verdict

B generated at ceda645e53316390d08b13df1183e29a85dba535 differs from the retained B. Its existing single indexed load is refused at B118668 after 4,564 processed instructions. Maximum direct frame offset is 400 bytes. The checker reports an unbounded minimum in map-value pointer arithmetic. The load used verification source c65d03ba6587a59916d4e33853e8757c12664b10. No load was repeated. The predecessor finalizer saved and dropped its worktree.

Named landed-source counts: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. The remaining fourteen requests follow acceptance and landing of this request.

Next: map B118668 to native P and record the measured cause or a type-preserving lowering correction.

Instruction diagnosis and continuation

The new refusal maps to native P0x14b0. The empty tied-register identity loses spill dependency transport; candidate dbf40d1be9 retains it. Its new regression fails before; 56 focused tests pass after. Generation and the single-claim comparison/load pipeline run in the background; result.md names PIDs, output paths and the exact next step.
