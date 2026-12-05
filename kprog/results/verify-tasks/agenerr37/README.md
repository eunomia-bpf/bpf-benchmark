# Arm64 Tracee copy-loop state separation

Requests: post-BYpc61, post-JKA8lH and post-xKDiTz. Retained cohort acceptance: Tracee 0/3 before; new verdicts pending.

The completed agenerr36 diagnostic captured 569,994 instruction visits across 17,417 instructions. B27705-B27707 each have 610 visits; B26442-B26444 each have 522. These are numeric-copy iterator calls. B27716-B27720 each have 506 visits at the copy exit near P 0x4b44 and the byte store at P 0x4c14. The destination map pointer has four intervals at B27716 and eight at B27719. Scalar and reference IDs are normalized in instruction-evidence.json.

The saved bounded-capacity candidate is restored. The measured copy loop now shares the existing out-of-line memory helper. Byte reads, byte stores, first-zero exits, result encodings, counts and fault outcomes are retained. One helper function remains in .text. Native P, the stock checker, timing paths and previously accepted requests are unchanged.

Candidate commits: 9a98b6ef70, f4fd44a7e6, 14517c03f7. The first two generation attempts stopped in the frontend; their complete logs and identities are retained under raw attempt1 and attempt2. The current generation uses 14517c03f7. Python syntax and git diff --check passed. Generation has at most three workers, CPUs 8-19 and 6 GiB per generation process. Guest loads run outside that memory limit.

Raw output: /workspaces/kprog-raw/agenerr37. The driver compares with the latest retained B through bsame.py, reuses identical and indexed verdicts, and reserves each different B before its first load. The collector indexes returned verdicts. New candidate verdicts count after landing.
