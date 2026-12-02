# Katran retained control-flow shape

Run `vfsmall17/rotate`, native program `balancer_ingress`, source parent
`a300e846a512c120e3d8d16023455567517ceb8d`, verification tool
`270188eed92fbcc3152e253a90ba61b86371f2b1`.

The linked native P contains 1884 instructions and 246 conditional branches.
The retained B contains 13503 instruction slots and 2018 conditional branches.
Its BTF line records place 244 branches in native JCC handlers and 1774 in
other instruction handlers. Neither control-flow graph has a cyclic component.

The retained stock-checker result is `BPF program is too large. Processed
16777217 insn`; closing statistics are 819664 total states, 1697 peak states,
61 maximum states per instruction and 232 bytes of stack. The complete closing
summary and object hashes are in `katran-retained-flow.json`.

The largest source records for added branches are native MOV_STORE_REG and
ALU_MEM_UNARY handlers. A MOV_STORE_REG source record has 192 branches; another
has 189. These handlers include auxiliary stack tag invalidation and saving.
The next compiler trial allows ordinary local-value optimization of the private
packed tag words while retaining typed pointer representative storage.

`inspect-flow.py` computes components from native branch targets and B jump
successors and attributes B branches using their retained BTF source lines.
It reads retained objects and starts no load.
