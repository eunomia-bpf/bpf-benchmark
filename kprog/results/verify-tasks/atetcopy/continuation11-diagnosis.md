# post-3zovZd structural comparison

This step compares retained B and reconstructs source and pre-PEI MIR for
inspection. It performs no new checker load and lands no production change.
The existing native proof objects have the same SHA-256:
036a4d7f10fec9af354797f2daf68c7847db5f3171723b63cb532a9a812f8c06.

| Retained run | Verdict | Processed | Stack | Main slots | Subprogram calls | Main conditional branches | gotol |
|---|---|---:|---|---:|---:|---:|---:|
| candidate12, receipt 47ed5dbfbd | accepted | 9913749 | 456+0 | 8114 | 23 | 706 | 0 |
| continuation10, receipt d30b946380 | refused at analysis limit | 16777217 | 344 | 8436 | 0 | 777 | 8 |

The accepted object also has a 30-slot .text subprogram. Its scalar probe
read routine accepts a caller-owned value slot, base, displacement and width.
The refused object has no .text code section. Commit 7781c68d58 changes this
routine from noinline to always_inline. This is a concrete change to inspect
before assuming byte-copy outlining explains the analysis growth. The
comparison does not establish which change caused the refusal.

The reconstructed generated source has zero ARM64_SIM_L_COPY_SCALAR8_INTO
invocations. Thus the byte-copy outlining pattern does not match this P.
The eight actual gotol instructions are B2814, B3672, B5304, B5417, B5649, B5730, B5836, B7024; continuation11-long-jumps.txt retains their context.
The attached JSON and decoder count real instructions and skip the second
slot of LD_IMM64. Main code grows 322 slots and gains 71 conditional tests.

The loaded continuation10 artifacts record one exit-layout inversion:
MIR document 1, block 1193, exit 1210, continuation 1194. Reconstruction at
worktree base 09963760f8 plus continuation10-production.patch produces the
corresponding 1194/1211/1195 choice. Its debug location is generated line
2750, native P0xd28 RET dispatch. It is a return-address dispatch exit,
not the P0xb54 copy-loop comparison. MIR block numbers are not final B labels.
The reconstruction is diagnostic, not another loaded run.

B6212 in the retained refusal remains the final logged jump, with the
preceding offset 134..141 and the map pointer range 0..16383 retained in
the continuation10 register window. No P-side classification is assigned.

Next: start a fresh worktree with continuation10-production.patch. Preserve
constant-width scalar-read specialization across a B subprogram boundary,
then generate changed post-3zovZd and load that fresh B once. Compare with
this retained structural record; after acceptance cover the other fifteen.
Keep the newer copy, comparison, sign and branch semantics. If it still
hits the analysis limit, inspect the RET-dispatch inversion with the
MIR/debug evidence under /workspaces/kprog-raw/atetcopy/continuation11/.

Raw B disassembly, source/MIR windows, reconstruction scripts and logs are
in /workspaces/kprog-raw/atetcopy/continuation11/. Source reconstruction
used kprog/verify at 7af777daa2130dff6b77289e410a0e3e1cdbb473 only as a
reference; there are no new loads in this session. The retained
continuation10 load used that verification-tool commit and 7.0.0-rc2+.
