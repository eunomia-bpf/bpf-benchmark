# formal82 result

3166801a6ce31e0aec38ffc8bc4c6f9e271e41c4 Bind halfword pre-access proof to current exported temporaries
c77dd4dbe3068a9e745b0bb3c4c2ef05d8bc2f87 Bind halfword address and tag reads to current exported temporaries
2c6f03dff79ef18846c74529e06ed7bc6cc8e519 Bind halfword dispatch proof to current context-read temporaries
8e03baf3f8a06f07da5d3f13bedc4e73dc459ea0 Bind halfword pointer walk to current exported temporaries
2b33fadf2c096c22a531c3681713f7367eef6225 Bind composed halfword data read to current exported temporaries
b4d739eb91f234cee0373f7846ee08cbc1ffd13a Bind complete halfword read sequence to current label30 source
e0162e5e858bdbc0a8afb67a4ab22d82a61c296e Bind halfword preservation and post-writeback to current temporaries
981eea907c15f7dd500616741cfbe9fdd40cbb16 Bind halfword result tag read to current exported pointer temporary
a85e48eb6dd16962020493672a96900525ef5661 Bind whole halfword refinement to current label30 source
a823ecc2bc4cd73dbd4c0ff433849f9e20e2744c Bind next ADD proof to current label34 loop body
360fb4570dec534b6642c85503063c90ad40fd95 Mark ADD modifier proof environments noncomputable
1084955dcf69da6cfde830db7de0bd5f44f16631 Mark ADD immediate tail proof environments noncomputable
985c4e410c1a3d237935fc52655fd8308335a6cc Bind next ADD tag-reader proof to current call temporary

Production source delta: 0. 13 proof modules committed and pushed; 98 -> 98 theorem/lemma declarations; added or removed declarations 0. 13 current-source focused checks pass; source and log hashes are in verified-sources.json. No admission was added.

Application-named proof modules/declarations before -> after:
Cilium: 568/4717 -> 568/4717.
BCC: 0/0 -> 0/0.
Katran: 0/0 -> 0/0.
OTel: 0/0 -> 0/0.
Tetragon: 0/0 -> 0/0.
Tracee: 0/0 -> 0/0.
These are proof inventory counts. No per-program checker load or timing run was performed; retained checker verdicts remain with their programs.

O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1; all six source hashes match. New complete obligations: 0/0/0. M6 audit: all 662 retired paths remain absent (233 legacy proofs, 140 generated Lean contracts, 140 JSON contracts, 149 generators/tools), additional removals 0; 1240 frozen hashes match and 140 canonical C headers remain.

The label30 pre-access theorem and its complete packet halfword read/write composition now compile on current source. The missing pre-access closure was its stale result environment (_t1340..1343 instead of _t1346..1349), so no tag-storage premise was added. Current label30 is statement 1501; current label34 ALU loop body is statement 1512.

Full lake build terminated with exit 1 and make check terminated with exit 2. The running build read earlier module versions before their focused fixes; its logged NextALU and HalfSequence errors remain recorded alongside the later passing current-source checks. New proof failures are summarized in full-build-progress.json. Whole-package lake build and make check are not claimed passed.

Exact next step: prove X86ProducerPushRspSource.stackTail execution after cache/storage exit, then compose enclosing loops. Start from X86ProducerPushRspSource.lean, X86ProducerPushExitSource.lean, X86ProducerPushExit.lean and X86ProducerPushReturn.lean; exported source is Clight/X86ProgramProfileParts/Part027.lean, statement s_x86_sim_inline_arm_DISP_PUSH_70, second sequence component. It reads source register3 tag through the genuine helper, computes stack offset from current RSP plus 48, and contains pointer/tag stores. Thread the reached environment and heap through Exit/Return/deallocation. X86RegisterTagSite.execute supplies the tag-helper execution theorem; push-tail-outline.txt retains the statement outline.

Start from terminal-checks.json; fix remaining current-source refusing modules in order before the next full build and make check. PUSH tail composition and both whole-package checks remain required for M5 closure.

Additional exact blocker: Arm64CompareDispatch.lean private after_width (line 191 in compare-draft.patch) uses one 108-step path expansion per width. The noncomputable declaration fix reaches that proof, but its whnf elaboration still exceeds 2,000,000 heartbeats at 137.64 s, peak PSS 1,983,958 KiB. The candidate was retained as compare-draft.patch and removed from shared source; no failed proof edit is left. Split the actual gate execution proof into kernel-checked segments. Remaining PUSH prerequisite source/environment migrations are in X86ProducerPushStackSetup.lean, X86ProducerPushMetadataSource.lean and X86ProducerPushStorageSource.lean; Arm64CiliumCallerWriterGuard.lean also has a source-binding failure. terminal-checks.json lists all observed first errors.

No background job remains. Full lake build exited 1 after 793.93 s; make check exited 2 after 119 s. The final comparison attempt exited 1. Raw command logs and monitor receipts remain under /workspaces/kprog-raw/formal82/.

Snapshot UTC: 2026-12-04T10:00:15.642156+00:00
