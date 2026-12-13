Prepared AArch64 joined unsigned comparison candidate

Candidate source: 2b7a50ae3e6527eb3c25f229b538d740f48f0845, preserved and unlanded. It recovers d5cce029f0 prerequisites and expresses joined unsigned W comparison edges directly on their architectural operands. kprog/docs/design.md Safety Transfer requires corresponding observable accesses and control flow to match P.

179/179 verification unit tests passed. The new boundary/randomized regression checks unsigned branch decisions, NZCV and unchanged upper X bits. Process-filter post-5sOQk2 generated in 52.5 s, has one 256-byte frame and differs from its preceding B. No retained index match exists. Control post-1DUesK generated in 0.5 s and is byte-identical to its retained accepted B; its acceptance is reused without a load.

The preceding d5cce029f0 process-filter B was refused after 457673 instructions at bpf_probe_read_user, with a size operand having smax32=126 and umax32=0xffffffff. Its joined unsigned guard is recorded in refusal-source.json. The two argument-filter B fit 512-byte frames and were refused at pointer alignment arithmetic after 1007094 and 1753931 instructions respectively. Their exact logs and result JSON are preserved here.

No new first observation started this turn. Controller 433341 continues the existing serial queue; guest 435802 observes post-fSeJSO with 32 GiB and one worker. The candidate observer is appended to the pending pair-scan callback, before that callback's pair-scan observation. All candidate contexts, comparisons and frame records are ready under /workspaces/kprog-raw/cxa-signedrange/. On named acceptance, its land.py recovers source in a fresh task worktree, reruns unit tests and lands through wt.sh; harvest.py associates exact native-input twins after landing.

Acceptance remains 277/349. Requested Linux 6.19.6 ARM64 validation is outstanding; the available local kernel is 7.0.0-rc2+. No kernel or verification binary was changed. The worktree is saved/dropped; completed compiler scratch is cleaned. Only serial checker completion remains for the prepared candidate.
