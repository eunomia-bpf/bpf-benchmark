# CMP gates and current clearing source migration

Source commit: c68b29ba5d20885392ad0bf40cb6f55acc094e23. Twelve proof modules compile against the current exports. Production source delta: 0.

CMP width return and sixteen independent source gates compose the existing 108-step branch execution. Temporary identifiers match the current export. The complete module passes with one million heartbeats. PUSH metadata clearing now records its actual eight commands: an ordinary shared-word read/store and the retained volatile pointer store.

The application inventory, scoped O1/O2/O4 witnesses, frozen hashes, focused checks, build commands, source hashes and terminal diagnostics are recorded in adjacent JSON files. Whole-package closure remains open.

Commits:

- 49629255984fd53babcc5fe0b70d6abac2080c48 Bind caller table initializers to current exported source fragments
- 877cbdbfbc9195f094b8af5fe9670b2363ffea33 Split CMP dispatch into kernel-checked source gate proofs
- 16f9cec255735e77efeee95dcc8cc9624087e875 Mark Arm64CompareOperands proof environments noncomputable
- 88dee51ace80cd945ddebcfb4946dc124dd478d0 Mark Arm64MulBody proof environments noncomputable
- 81513b94544e9f90c736f253bb35e129fa4f31fb Mark Arm64AddRegisterBody proof environments noncomputable
- 37f43f263166f63b09485e78ac4bec84596f9a2c Mark Arm64AddImmediatePointerCall proof environments noncomputable
- 6a187a727f9d73fca8b52e9459fbae9f1c9c02d0 Bind next ALU sequence to current exported source
- 85ffcd4a2f50d785910afd4fdb1fc36e5912cfd9 Migrate PUSH metadata clearing to current eight-command source
- c0cc4b1b52f126d5d04fd977a1136be9232ac7b6 Migrate caller table writes to current source and temporaries
- 99ae39e30a0daf9da51e4a1c289d44cf81242b47 Migrate Arm64CompareRhsCall proof to current exported source
- 3baa23d4ce233a5158ded963c3c2145543e43aa9 Migrate Arm64AddImmediateBody proof to current exported source
- c68b29ba5d20885392ad0bf40cb6f55acc094e23 Migrate Arm64CiliumCallerConfigNextPair proof to current exported source

Final checks:

- lake-current: exit 1, 123.22 s, peak PSS 4003984 KiB.
- make-current: exit 2, 112.31 s, peak PSS 4004336 KiB.

Next: prove X86ProducerPushRspSource.stackTail and compose the Kseq continuation in X86ProducerPushExitSource. Migrate X86ProducerPushMetadataClearWord to the eight-command source, replacing its retired wordAddress/copyWord volatile-load path with the actual ordinary word read/store. Then repair Arm64CiliumCallerExit source composition and newly exposed modules in terminal-errors.json. Rebuild the whole package and run make check.

M6: all 662 retired manifest paths are absent; all 1240 frozen hashes match; 140 canonical C headers remain. No additional removals were made.

The current-source build reports seven remaining modules: Arm64ModifiedRead,
Arm64AddImmediateCallRights, Arm64AddImmediateCall, X86ProducerPushExitSource,
Arm64CiliumCallerConfigNextLabel, X86ProducerPushMetadataClearWord and
Arm64CiliumCallerExit. The first three start with noncomputable environment
definition errors; the label module has a downstream source-binding mismatch.
The exact source line and first diagnostics are in terminal-errors.json.

The retained PUSH tail source excerpt contains thirteen loop nodes,
twenty-seven temporary assignments, two helper calls and three builtins.
Its first reads bind _t'258/_t'259 before ___x86_sv_at. Its helper calls are
_x86_sim_inline_reg_tag and _x86_width_effective. The next proof must execute
these actual source effects before composing returnControl; the loop-only
exit decomposition starts too early at Kseq stackTail.
