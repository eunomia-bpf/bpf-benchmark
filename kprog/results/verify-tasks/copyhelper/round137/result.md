copyhelper137 — completed state-capture mapping

Source candidate: e227d59501e10b424b7c4fc289dce65631b156d9, with saved ancestors 0a72534861 and 574bc142bb. No production change landed. No B was regenerated or loaded in this session. No task worktree was needed for this diagnostic step.

The copyhelper136 capture and analysis both exited 0. The rotating capture contains 475,704 instruction-state records for 5,766 distinct B instructions. Its retained full-state.log.gz SHA256 is 7ddab3366e28e5269228756463e680bcd4a4fa61ab92c03389d7a83167768a77. Counts describe the captured records only.

BTF line records and decoded native instructions establish these groups:

- B96874–B97322: 30,994 records; native branch P0x4373 and qword-copy loop P0x43a9–P0x43bf, including the ordered load P0x43ab and store P0x43af. B97272/B97273 each appear 444 times. B97272 has 298 R1=0 and 146 R1=1 outcomes.
- B110030–B110445: 20,201 records; qword-copy loop P0x458b–P0x45a0, including load P0x458d and store P0x4591.
- B122694–B123029: 24,128 records; native branch P0x471f and qword-copy loop P0x4752–P0x4768, including load P0x4754 and store P0x4758.
- B99752–B99757 each appear 426 times at the P0x441d/P0x446f join. The B99756 cursor/progress reload has 34 distinct interval descriptions after removing scalar IDs. Its first retained interval is 1744..5844; its last is 1784..9979.

The highest aggregate source-line count is 12,693 records for line 13116, the generic lowering of P0x4284 `add r13,r14`. Generic progress additions at P0x446f and P0x47d5 account for 6,330 and 6,864 records respectively. These mapped sites and repeated iterator/residual paths identify where the captured work accumulates. Counts alone do not establish which source-equivalent transformation will reduce the complete processing count.

The indexed ordinary verdict remains refused at source e227d59501: 16,777,217 processed instructions, combined frame 512 bytes, stopping at B112994/P0x4648. The diagnostic verdict is also refused; its rotating checker log has no processed-count summary. Its vlog summary is retained separately, without substituting ordinary-load values into that diagnostic.

Counts before -> after: named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8. These are inherited counts; no census ran. post-vGBOlO retains the shared indexed refusal documented in round136, with no additional claim or load here.

Exact next step: restore 0a72534861, 574bc142bb and e227d59501 in a fresh task worktree. Inspect the all-path register tags and flag liveness at P0x4284, P0x446f and P0x47d5, then prove whether scalar-only progress-add lowering can replace the generic tagged operation at these measured sites while preserving native modulo-64-bit results and live flags. Unknown tags or live flag differences retain the decoded operation. If this proof supports a change, generate only post-fg2gAp and post-vGBOlO, compare against their retained B with bsame.py, claim each different B, load only reserved B once, check combined frames <=512 bytes, and land only on a named gain.

Blocker for production: an all-path scalar/tag and flag-liveness proof for the measured additions has not been established. There is no running background job from this session. The measurement-and-instruction-evidence completion condition is met.

Artifacts: this directory retains instruction-evidence.json, analyze.py and vlog-summary.tsv. Original capture and verdict logs remain under /workspaces/kprog-raw/copyhelper136/diagnostic/ and /workspaces/kprog-raw/copyhelper135/loads/. The decoded native listing and analysis log remain under /workspaces/kprog-raw/copyhelper137/.
