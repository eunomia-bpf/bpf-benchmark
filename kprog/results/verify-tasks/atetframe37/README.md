# arm64 Tetragon interval identity

The named Tetragon cohort has 0/16 accepted before and 0/16 accepted after this step. Both representatives retain refused verdicts from atetframe35. New generations: zero; new loads: zero; production changes: zero; new tests: zero. Other applications were untouched.

Candidate source 6b94e2689846883b35036d9d62a922ec1d050e5b generated the retained objects through the atetframe34 scalar spill experiment. candidate.rc is 0. Both direct frames measure 376 bytes, and each rounded call chain is 384 bytes. Compared with atetframe33, both B differ. Compared with the latest retained objects in atetframe35, bsame reports same for both. Shared-index claim returned exit 0 (retained) twice; the load driver stopped without launching a guest.

| Request | Retained verdict | First instruction | Processed |
| --- | --- | ---: | ---: |
| post-BZEDvA | refused | B521013 | 1325 |
| post-JJoagQ | refused | B520975 | 1240 |

The first refusal is an unbounded process_call_heap access. Source post-BZEDvA P0x174 loads w8, P0x178 compares w8 with 4, P0x17c takes the greater-than path, P0x180 forms the indexed address, and P0x184 loads its 32-bit value. post-JJoagQ has the corresponding sequence at P0x128 through P0x138. The fallthrough index is therefore 0..4; the final access has constant offset 24224 and a scaled index at most 16 within the 25632-byte map value.

For post-BZEDvA, B520936 loads the scalar, B520938 copies it to R6, B520939/B520940 zero-extend R6 with left/right shifts, and B520941 compares W1 with 4. The checker narrows R1 to 0..4, while R6 remains 0..4294967295. B520954 copies R6 into R3 and B520955 scales it by four before pointer formation. The final access is B521013. The second representative has the same scalar-identity loss. instruction-evidence.json records the exact compact native and checker windows, object/context identities, source commit and verification-tool commit.

The loaded objects and verdicts remain under /workspaces/kprog-raw/atetframe35/. These historical loads used verification-tool commit c65d03ba6587a59916d4e33853e8757c12664b10 and verify-b SHA-256 3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c. Current comparisons, contexts and index responses are under /workspaces/kprog-raw/atetframe37/. No new index reservation was acquired.

The unlanded atetframe34 worktree was saved and dropped at 2026-12-05T20:04:23Z, before its TTL. Its candidate commit remains in the object store; the saved patch directory is /workspaces/kprog-raw/worktrees-saved/kprog-atetframe34-20261205T200423Z. No production change was landed. This completes the task's measured-cause endpoint with instruction evidence.
