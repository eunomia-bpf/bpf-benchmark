# Arm64 copy-tail interval preservation

The two representatives at c7829e5958886e52f1134465094196eeb4f08801 were each loaded once in arange40-001 and indexed. Both were refused at B19326 after 4,445,972 processed instructions, with stack 512+0. This receipt preserves those verdicts with zero reloads. Their exact objects, contexts and logs are in inherited-records.json.

Cohort accepted/refused before and after: Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6. The other 19 retain their recorded instruction evidence in retained-cohort.tsv. No production change has landed.

Work continues from emit_copy_region in kprog/verifier_shaping.py in the arange38 task worktree.
