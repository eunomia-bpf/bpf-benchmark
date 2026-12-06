# post-HZ4h1r entry-state lifetimes

Completed the measured-cause endpoint. Production changes: zero. The task worktree at 6d05e4f69f was inspected and dropped. There were zero generation runs, checker loads, captures or new verdict-index entries in this task. The existing objects were compared with bsame.py; the result is different. Native P and all retained verdicts remain attached to their source commits.

| Application / named request | Accepted before | Accepted after |
| --- | ---: | ---: |
| Tracee / post-HZ4h1r | 0/1 | 0/1 |

Retained B and verification source 6b88f118bf: refused at B11999 / P0x2664, processed 16777217, frame 488 B. aframe178's existing capture supplies 126 complete B7559 / P0x133c snapshots, with 63 classes after reference-identifier normalization. This task reads that capture without taking another capture or loading that B again. The independently recorded newer B and verification source aa16b20cc8, from aframe180, is refused at B22095, processed 16777217, frame 480 B. Its classes have not been measured here.

The retained source reconstruction matches every one of 4693 nonzero BTF source-line records; 166 records have line zero. The native layout has bias 288 B and 36 logical saved-tag slots. Native first-read/definition traversal at both P0x12e8 and P0x133c preserves slots 5,6,7,8,9,10,11,12,13,14,26. The existing helper-result stack-alias exclusion holds for the request.

| Packed field | Varying native slot | Saved word | Dead varying bits | Live sibling slots |
| --- | ---: | ---: | --- | --- |
| fp-160 | 15 | -168 | nibble 7, bits 28..31 | 8,10,11,12,13,14 |
| fp-168 | 2 | -272 | nibble 2, bits 8..11 | 5,6,7 |

B7525-B7527 at P0x12e8 read-modify-write fp-160 with mask 0xffffffff0fffffff for `strh w28, [sp, #120]`. The sibling P0x1160 branch can reach P0x133c directly, skipping that store. B4510-B4513 at P0xdd4 modify fp-168 with mask -3841 and tag 0xb00 for `str x9, [sp, #16]`, independently confirming slot 2. Neither slot has a saved-representative read before its next definition or exit from P0x133c. Slot 15's next definitions include P0x13c4 and P0x151c; slot 2 has no later saved-representative read. Native architectural bytes, including partial stores and helper key-buffer effects, remain necessary and unchanged.

The complete fp-160 and fp-168 words carry live sibling tags. Examples: slot 7 is read at P0x14b8; slot 6 at P0x1508; slot 5 at P0x1534; slot 10 at P0x1484. These lifetimes therefore keep every live sibling tag, so normalization applies to the dead nibbles only. Masking only the two proved-dead nibbles in the existing snapshots leaves 63 projected classes, exactly the observed original count. This is a projection, not a changed-B measurement.

All 25 varying fields have a retained-B first-use/definition map. Seventeen fields have no direct read before full definition; that direct-access result does not prove the absence of indirect frame reads. Conservatively projecting those fields away as well as the two dead nibbles leaves 28 classes. The remaining first uses include R8 at B7561/P0x133c, fp-328 at B7960/P0x1508 (`ldr x29, [sp, #48]`, native slot 6), fp-104 at B8491/P0x166c, fp-192 at B8955/P0x17ec, fp-336 at B9924/P0x1bc8, and fp-376 at B10588/P0x1ae8. These are instruction mappings, not permission to clear those fields. Helper argument counts come from the retained standard helper prototypes; relocated and subprogram calls remain conservative.

The two dead saved-tag nibbles do not account for the 63 entry classes. This result supplies a measured reason to continue with the remaining pointer/interval and representative lifetimes rather than reset the measured whole words. No production normalization or speculative changed-B load was added.

Exact next step: use the already indexed aa16b20cc8 object in artifact-identity.json, not a regenerated object. Check for an existing diagnostic of that exact canonical B, then take its first processing-limit state capture if absent. Map the new stopping B22095 and its P0x133c entry with that source's BTF lines. Relate its live pointer/interval classes to native slot 6 (P0x1508) and the first-use regions P0x166c/P0x17ec/P0x1ae8/P0x1bc8. A future transformation may normalize only proved-dead auxiliary components, preserving every live tag, native byte and helper effect; generate in a fresh task worktree under 6 GiB, compare canonical B, and claim/load a different reserved B once in 16 GiB, then land on named gain.

Blockers: no operational blocker. Acceptance and a semantics-preserving reduction of the remaining classes are open. All analysis processes exited, and the task worktree was removed. This task has no background job or transfer server.
