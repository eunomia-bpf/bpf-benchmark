# Saved return-selector spill evidence

Request `arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ` (Tetragon).

The predecessor pipeline completed and saved/dropped its worktree. Candidate
`2363678f05a739a1aac41f40005264396dceec46` compares **same** with the retained B
from `50d248947fc8a9738370408cb9b022fee2fff61b`: executable digest
`8a0f266f6392405147102f7e920c4ca55ed70976d7ae45a10434581b1bc5d82e`.
The retained B remains refused at B47011/P0x2980, after 10,010,225 processed
instructions, with stack depth 408 bytes. The verification source commit is
`c65d03ba6587a59916d4e33853e8757c12664b10`. This task used the saved load log;
new generations, claims and loads are each zero.

The measured cause is the placement of the saved return selector in a map:

- Native calls at P0x944, P0xaa8 and P0xb28 supply X30 values 0x948, 0xaac and
  0xb2c. P0x28e8 saves X30 to `[sp,#16]`; P0x2978 restores it before P0x2980.
- B8652 records a store of 2376 (0x948) at offset 0 of `.bss.kprog_stack`.
  ELF symbols identify bytes 0..127 as `__kprog_scalar_spills`; architectural
  `__a64_stack` starts at offset 128. This is the externalized representative.
- On the terminal restore path, B46598 has CODE tag 9 and B46612 has slot 2.
  The bound representative read B46615 reads map offset 0 as `scalar()`.
  B46616 transfers to B45983; B46060 stores the unknown selector to fp-192.
- B46626 reloads fp-192 without a finite value set. B46711..46713 compare
  against 0x948, 0xaac and 0xb2c. The checker reaches the other-target return
  instruction B47011. Its refusal remains recorded.
- In the generating source, `externalize_scalar_spill_components` selects
  scalar components except context-tag components and rewrites their storage
  to `__kprog_scalar_spills`. A finite code-address scalar still needs its
  dependency retained locally for ordinary checker value tracking.

`instruction-evidence.json` records native instructions, decoded B operations,
log observations, symbols, source identities and the comparison. `vlog.txt`
contains the first-view summary from the full saved checker capture.
Raw analysis and input references remain under `/workspaces/kprog-raw/atetframe262/`
and `/workspaces/kprog-raw/atetframe257/`.

Named counts before -> after: Tetragon **0/1 -> 0/1**. BCC, Cilium, Katran,
OTel and Tracee each **0/0 -> 0/0**. These are this task's cohort counts.

The measured-cause endpoint is complete. Production changes: none. The task
worktree was saved and dropped. No jobs remain running.

Next step: retain the return-selector dependency component in local frame
storage before scalar spill externalization. Derive that dependency from return
dispatch dataflow rather than a request or storage-index special case. Preserve
the native values and other-target return arm; check frame depth at most 512 B.
Then generate only this request, compare with the retained B using `bsame.py`,
and claim/load a different B once, recording its own verdict.
