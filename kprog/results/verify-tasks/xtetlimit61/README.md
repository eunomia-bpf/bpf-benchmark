# xtetlimit61: diagnostic capture and source mapping

The Tetragon shared-B group retains 0/14 acceptances and 14/14 refusals. B at candidate 3c17c36b197203ab2901e8c2cf3b1bc2caaa93e7 is indexed refused at the processing limit, 16,777,217 processed instructions, B30518/P0x1f31. Its frame is 504 bytes, rounded to 512 bytes. This task generated no B and ran no ordinary load.

One diagnostic state capture is running for the retained B using the established x86 capture library. It uses CPUs 8-11 and a 16 GiB guest, outside the generation-only memory limit. Guest source identity and B identity are in identity.json. The runner writes a histogram and normalized interval/tag samples for B30510-B30525, maps target and hotspot instructions to BTF source records, and gzips the full-state log after analysis. The existing indexed refusal stays recorded.

instructions.json records the target bytecode and BTF source mapping. B30516 reads a u32. B30517 and B30518 zero-extend it through left/right shifts by 32. B30519 reads metadata at fp-448, B30520 selects its low byte, and B30521 tests stack tag 4. The generated caller at line 15632 is the predecessor-mapped P0x1f31. The target instruction alone does not establish a dominant cause of state growth; the diagnostic histogram supplies the visit counts and state samples.

The candidate stack applied cleanly in the task worktree. wt.sh drop saved its patch and removed the worktree. No production change was made. result.md records the background PID, output paths, estimated finish and exact continuation. The continuation reads this capture, records measured intervals and joins, and uses that evidence for the next source-faithful lowering change.
