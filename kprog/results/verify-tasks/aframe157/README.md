aframe157: four-slot arm64 copy-tail metadata verdict

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).

Candidate ff404ae5c708ab97f39475348bc60715dbd24fb4 restores the saved lowering chain and separates metadata slots 16..19 from 20..23 into independent four-slot words. Complete four-bit tags and native memory operations are preserved. Metadata allocation adds eight bytes when slot 20 exists. This follows kprog/docs/design.md, 按程序特化 step 2, compile-time simulator specialization.

Host checks passed for 13 capacities (1..64 slots), all 16 tag values, sibling preservation and the split boundaries. The 50-slot case passed 51,200 updates and 2,560,000 reads. Generation completed in 160.0 seconds under the 6 GiB generation-process limit. bsame.py found different executable sections/relocations relative to retained aframe154 B. Claim exit 1 reserved the candidate; exactly one ordinary guest load was performed and its refused verdict was added to the index. Guest validation had no generation-process address-space limit. Verification source: ff404ae5c708ab97f39475348bc60715dbd24fb4.

The candidate was refused at 16,777,217 processed instructions, first refusal B11783, stack 480 bytes. BTF source line 42759 reconstructs exactly and maps B11783 to P0x3318, strh w10, [x11, w9, uxtw], the halfword store previously measured by aframe156. The metadata split preserves the tags but this B still reaches the processing limit at that native operation. The preceding retained B at bfd07bc8ba remains refused at B11031, 16,777,217 processed instructions and stack 456 bytes; its verdict is retained. No new state capture was run for this candidate.

Tracee named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused. Other applications: zero generations and zero loads. Full application totals remain with the coordinator census.

No production change landed. Candidate commit ff404ae5c708ab97f39475348bc60715dbd24fb4 was saved and the task worktree removed at /workspaces/kprog-raw/worktrees-saved/kprog-aframe157-20261206T062640Z. Generation PID 607991, Spark driver PID 1862081 and the guest load have completed. Transfer/recording server PID 612161 exited after finalization. No task worktree or background job remains.

Raw object, context, generation log, scripts, result archive, indexed verdict log and evidence remain under /workspaces/kprog-raw/aframe157/. Evidence: instruction-evidence.json and source-map.json; checker summary: verdict-summary.txt; completed lifecycle: finalize.done. Relay request aframe157-1 and its response are retained. An in-progress receipt write raced with completion; this final receipt records the completed verdict.

Exact next step: inspect the candidate's remaining state distinctions at P0x3318 with one diagnostic capture of retained B ff404ae5c708ab97f39475348bc60715dbd24fb4, using the retained batch-157.tar.gz and unchanged context. Keep that diagnostic separate from the indexed refused verdict. Use its instruction/state evidence to choose the next semantics-preserving metadata representation change; restore the saved candidate in a fresh task worktree only when implementing that next change. Do not regenerate or perform another ordinary verdict load of this retained B.
