# Arm64 Tracee constant-slot candidate verdict

Tracee post-TNNfTY remains 0 accepted / 1 refused before and after. Application-wide totals remain with the coordinator census.

Candidate f306fab290 differs from the retained numeric-iterator B. Its existing claim was used for one first load after repairing the input transfer. The stock checker refused at B16544 after 16,777,217 processed instructions, with reported stack 464+0 B. The verdict is retained in the shared index.

One permitted rotating state capture records 601,689 instruction visits across 9,675 instruction indices. The leading measured region is B16881 onward at P 0x2f34 (byte load) and P 0x2f38 (byte store), with 2,263 visits per leading instruction. Sampled state differences include R1 and R9. The compressed 1 GiB capture, its histogram and source mappings are retained under /workspaces/kprog-raw/aframe78/.

No production change landed. The complete aframe78 candidate chain was saved and its worktree removed. See result.md for the next step and instruction-evidence.json for exact evidence paths.
