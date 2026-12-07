# post-JJoagQ private spill lifetime continuation

Tetragon named cohort: 0/1 accepted before; 0/1 after. Candidate generation is running; its verdict is pending.

B at a581e33b4b has the same executable, relocations, map/data content and BTF type digest as B at 56c2a54082 (bc84ad8b1f4987e1df9e3d26e7e30f7579f11e5c88b5d0a8eb97f6792fd33ab6). The retained refusal is reused without a load. Its recorded limit is 16,777,217 processed instructions at B8204 / P0x190c; direct stack depth is 416 B. Retained captured form counts at B8204 are fp-264=53, fp-280=52 and fp-344=51. Capture evidence remains /workspaces/kprog-raw/atetframe283/release-count.json and measured-result.json.

The predecessor emitted 703 eight-byte lifetime ends and zero word lifetime ends. The word-access recognizer matched STW while LLVM word stores use STW32. Candidate 74573029bc recognizes STW32 and normalizes a nonescaping private store to zero when CFG liveness proves no subsequent read before a full overwrite or exit. It preserves observable native values and follows design.md step 2, specialization of the faithful interpreter. Six lifetime tests cover branch/loop reads, overwritten stores, 32-bit truncation, packed halves and excluded address/overlap uses. Twenty-four support tests pass with the test module path set.

The predecessor's support run recorded three import errors. The current focused support invocation includes the dependent test module directory and succeeds. The generated predecessor bytecode keeps its recorded refusal.

Restored prerequisites are 5e6a104554, 4339dc4858 and 45269168b6. Candidate changes are committed in the task worktree and await generation and a first verdict for any changed B. The previous worktree was saved to /workspaces/kprog-raw/worktrees-saved/kprog-atetframe292-20261207T084434Z and removed.

See result.md and state.json for the running PID, output paths and exact continuation. Raw output remains /workspaces/kprog-raw/atetframe293/. The prepared collection driver records the source and verification commits and validates transferred artifact hashes. No service or load was started.
