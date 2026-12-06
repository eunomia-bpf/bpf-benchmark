Saved production candidates; no landing:
38d161732d Preserve the counted-loop candidate for x86 state analysis (restores beedc529a6).
5ac2e82d41 Specialize saved-cell matching to the requested load width (restores ac0452d039).
ba6c06df97 Preserve scalar word representatives across partial stack stores (restores f74088b831).
96bd4b829d Select scalar word representatives from incoming native addresses (restores cab269b422).
89d41cf6b3 Reconstruct x86 derived frame addresses at their reloads (restores 9001dc2739).
3b1061b760 Store x86 tag metadata in its exact 32-bit payload (4 added and 5 removed code lines, plus 2 evidence rows).
Tetragon named cohort: 0/14 -> 0/14 accepted; 14/14 retain refusals. Other applications outside scope.
Slot 216: nine reaching stores, one load; live at entry to 2,596 machine blocks. Definitions are zero or a four-bit tag masked with 15. All ten physical registers have conflicting uses/definitions during the lifetime. All instruction, scalar-definition and CFG evidence is retained.
Restored baseline bsame same as B at 9001dc2739; zero baseline loads. Candidate bsame different; claim exit 1 reserved; exactly one load, indexed refused at B2228/P0x61f after 1,052 processed instructions. The source instruction stores RAX to [RSP+112]; B2228 adds R8 to a buffer_heap_map value pointer, and the checker declines the offset interval. Earlier B at 9001dc2739 retains its B28080 refusal.
Changing five tag payloads and inline binding pointers to u32 reduces the frame 520 -> 496 bytes (rounded 544 -> 512). Tag representation checks pass for 1,048,576 updates and 8,388,608 reads. Bytecode slots: 82,833 -> 77,767; stack loads: 13,751 -> 13,579.
Verification implementation revision: c65d03ba6587a59916d4e33853e8757c12664b10. B/proof, compressed MIR, logs, index records and scripts remain under /workspaces/kprog-raw/xtetlimit42/. No background jobs remain.
Exact next step: restore the six saved commits in a fresh task worktree; trace R8 at B2228/P0x61f from the reconstructed RSP through the associated metadata load. Preserve its full-width interval facts while retaining a frame within 512 bytes, regenerate, compare against B at 3b1061b760, claim/load a different unindexed B once, and land on a named gain.
Blocker: the candidate reaches the frame bound and is refused for the R8 pointer-offset interval. No infrastructure blocker.
