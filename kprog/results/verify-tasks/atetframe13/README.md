# Arm64 Tetragon packed release predicates

The sixteen named Tetragon requests retain 0/16 accepted before and 0/16 after this session. programs.tsv preserves the input verdicts with their source commits and bytecode paths. This session makes zero checker loads and zero index claims.

Candidate d1ee2aea2b9441c95aff86e3b6259dc7947240d3, Pack arm64 stack-release predicates into word masks, is committed in the task worktree and has not landed. It resumes the e6c3491281 storage candidate and prerequisites on master 335499e0c4, preserving the later memory-temporary changes. Its cumulative production delta is +96/-28 lines; freeze openings add three lines. The candidate follows kprog/docs/design.md:105, the faithful ISA interpreter specialized to the target program.

The changed release representation packs signed byte-interval predicates into 64-bit masks before reading environment bytes. Byte resets and word-tag intersection resets retain their original conditions. Native macro comparison with the retained release implementation passed 158,600 cases across 64-, 65-, 129- and 512-byte source stacks, including signed 64-bit endpoint extremes. It compares resulting bytes, tags and environment-read order. release-equivalence.log retains the four summaries; the harness is /workspaces/kprog-raw/atetframe13/check-release.py.

The retained e6c3491281 representatives each measure 696 B. Their deepest slots, 498 for post-JJoagQ and 503 for post-BZEDvA, contain source-SP-derived values at native add sp, sp, #0x30. The source-SP input itself is spilled in slots 436 and 441, respectively. Existing detailed slot evidence remains in /workspaces/kprog-raw/atetframe10/storage-values.json.

New generation is running only for post-BZEDvA and post-JJoagQ, with two workers, CPUs 8-19 and a 6 GiB per-process limit. Its bytecode and logs will be under /workspaces/kprog-raw/atetframe13/mask/gen/. The frame comparison is pending; no frame improvement is claimed. The background analysis compares each new object with its retained storage object using bsame.py and writes frames.json. Raw generation and analysis logs remain on the PVC.
