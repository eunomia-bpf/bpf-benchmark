copyhelper132 — primary map extent and origin-sensitive budget reconstruction

Completed the measured-cause step in the existing copyhelper131 task worktree. The source candidate is f940e5375219c6126074500a45a0519648148d48, including production candidate 96aeb902be. No new production transformation or bytecode was emitted.

Native address and frame proof:
- The decoded prologue has six 8-byte pushes and a 248-byte allocation: RSP = -296. P0x1309 reads [RSP+0x20], the private cell [-264,-256); P0x1207 reads [RSP+0x28], cell [-256,-248).
- The map-root equality at the save P0x334 is proved from the lookup return P0x3f. Restricting entry to P0x1f1 to the primary edge P0x1eb proves R15 = process_call_heap lookup result + 144 at P0x15c3.
- The decoded 32-bit AND at P0x1316 bounds the destination offset by 0x3fff. Both decoded unsigned length guards bound the helper length by 0xffe; the destination and length remain unchanged to P0x15c3. The write's end-exclusive offset is at most 144+16383+4094 = 20621, within the recorded 25632-byte map value. On the primary setup path the write is therefore disjoint from private slot -264 in the ordinary allocation model.
- Restoring secondary entry P0x29f recovers the unresolved all-path proof. Its chain is P0x334 save -> P0x1207 restore -> P0x295 ADD 144 -> P0x1f1 MOV R15. Exact preservation of slot -256 across that chain has 17 open write obligations: 11 helper calls and six stores. They are P0x28de, P0x3d3f, P0x1188, P0x117c, P0xfdd, P0xff8, P0x21a3, P0x1e6c, P0x21e7, P0x288a, P0x2f6b, P0x2f29, P0x2ef2, P0x1cbc, P0x3f79, P0x3812 and P0x4194. path-extent.json retains each affine expression and failure. These are missing analysis premises; no actual overwrite or semantic fault is asserted.
- The existing nonstack summary for R15 and callback-disjoint summary at P0x1089 are retained separately from exact allocation/extent equality. Neither is substituted for the missing all-path proof. The three existing changed-root/operation/entry counterexamples are detected; reintroducing the secondary setup edge restores the open obligations.

Budget representation:
The four decoded regions test zero before subtraction, take continuation on the sentinel branch, and exit at P0x62c on nonzero-budget exhaustion. With retained origin total T0 and nonzero origin budget B0, current R13 = T0 + B0 - current_budget modulo 2^64, including exhaustion. With origin budget zero, R13 = T0 + accumulated_selected_lengths modulo 2^64. The latter requires accumulated progress; current zero budget alone cannot distinguish the two histories. The origin-sensitive arithmetic check covers 182532 stage cases: 105592 nonzero-budget continuations, 38524 exhaustion exits and 38416 sentinel continuations. It also reconstructs each pre-ADD value by subtracting the selected length, so it does not license adding the length twice. Native origin capture, storage preservation and an emitted register/flag-preserving implementation are still open. No flags or native instructions were changed.

Retained verdicts and counts:
B at 74134bdd449cba86c6efd66358e49c30e7ea74ba retains the refusal for post-fg2gAp at B125895/P0x4778 after 16777217 processed instructions and the recorded 512-byte combined checker frame. post-vGBOlO retains the identical indexed refusal. identity.json retains the native and bytecode hashes. There was no generation, bsame comparison, claim, ordinary load, diagnostic load or census in this session.
Inherited before -> after: named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8.

Candidate commits saved, not landed:
96aeb902be — Retain residual-copy index proof candidates for cursor analysis.
f940e53752 — Retain saved residual-copy proof regression inputs.
The task worktree was saved to /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper131-20261206T092655Z and removed with wt.sh drop copyhelper131. No new production commit was made.

Exact next step:
Restore the saved candidates in a task worktree. Prove disjointness of the 17 writes from saved map-root cell -256, retaining a finite map extent on both setup edges; then rerun the earlier-base identities from P0x1309. Establish native capture/preservation of T0 and either B0 or sentinel accumulated progress, with a register/flag-preserving reconstruction and combined frame <=512 bytes. Only after this source-equivalent substitution is proved, generate post-fg2gAp and post-vGBOlO, compare with their retained B using bsame.py, claim changed B, load each reserved B once and land on a named gain. The all-path map-root preservation and native progress representation are the current blockers.

Raw output: /workspaces/kprog-raw/copyhelper131/round132/. Proof process PID 814904 completed; no running background job remains. The predecessor raw files remain in /workspaces/kprog-raw/copyhelper131/.
