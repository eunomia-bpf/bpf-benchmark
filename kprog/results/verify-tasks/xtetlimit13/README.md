# Fixed-width small stack fill

Application: x86 Tetragon; fourteen named requests sharing post-13aOPX B. Retained counts before: 0 accepted / 14 refused. Retained counts after this step: 0 accepted / 14 refused. No census ran.

The existing B at 6f3e980db25df5c4f0a711ddba4df5e1defb55a9 remains indexed refused at B48038 after 16,413,477 processed instructions, with a 496-byte frame. B48028 supplies scalar R2 to the map lookup at B48038. instruction-evidence.txt records the nearby checker instructions. This session performed zero regeneration or loads of that retained B.

Candidate 3bceb6ada3e87ccdd03b85333ccf493f74c8a31c restores the range tag erasure and sixteen-position counted fill changes from the f6e83cc27a chain onto master cf768afcbccede21f678a77a834ff9ad9fdb302f. It lowers stack fills through sixteen bytes into ordered fixed-width writes (8/4/2/1 bytes), preserving the existing range erasure and released-stack byte model. Other lengths and copy operations retain the counted byte loop. This follows design.md step 2: specialize a faithful interpreter to P and give B to the stock checker. The candidate is unlanded.

The actual old and new fill macros matched in 144,045 cases covering lengths 0..32, offsets 0..96, five stack pointers, three fill bytes and three destination tags. The comparison includes every memory byte, stack tag and released-stack observation. fill-check.json records the equal outputs. The first harness compile reported a printf format mismatch; correcting its format allowed both variants to compile with clang-18 -O2 -Werror and complete.

Generation and a conditional first load run under /workspaces/kprog-raw/xtetlimit13/. Pipeline PID: 109905; started 2026-12-05T18:51Z; estimated finish around 18:58Z. Generation alone has a 6 GiB address-space limit. The driver compares against the latest retained B under xtetlimit11/candidate12 with bsame.py, stops for same B and any claim other than newly reserved, and indexes each actual verdict. Guest loads run outside the generation limit. source.json pins source and verification commits.

Next step and process details are in result.md. No production change has landed and no new acceptance is claimed.

Evidence-path correction: 4b1d5b57208cf3dbcf4027c3a6d5f8fd546b5ad9 points the freeze opening at xtetlimit10/README.md. Generation source remains 3bceb6ada3; this later commit changes only the evidence path. candidate.patch retains both commits.
