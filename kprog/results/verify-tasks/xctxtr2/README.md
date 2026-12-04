Tracee context address lowering trial

Candidate 64f252da775fe6094c672a79c9dbbc439812705 preserves affine context-tagged LEA arithmetic. Five named requests generated successfully; all five B differed from retained B and each received one indexed checker load. Counts: 0 accepted / 5 refused before and 0 accepted / 5 refused after. Each native-object hash agrees with its generation artifact. Verification source identity is retained in verification-identity.json.

The first refusal for every new B is B206902: dereference of modified ctx ptr R2 off=80 disallowed; processed 12817 instructions; stack 472 bytes. P at 0x2cf7 computes context+80 and at 0x2d01 reads bytes [80,84). The B excerpt shows context+80 stored at frame offset -328, then reloaded and read with displacement zero.

entry-base-spill-evidence.json records R12 writes and the context spill at [rsp+0x10]. R12 changes roles before the read and is restored from that stack slot. A conservative register-only prototype recovered zero fixed reads because it did not carry stack spill facts. The prototype patch is retained at /workspaces/kprog-raw/xctxtr2/context-prototype.patch. Production changes landed: none.
