# arm64 OTel index bounds

Production commit: `e578d1ec88a1d29ffc04320c0d70ad09220b4ab8`.
Verification tool commit: `7af777daa2130dff6b77289e410a0e3e1cdbb473`.
Tested source: `069092a5cdcb38a0878754a2dee9df4aabbd1907` plus the patch and source
hashes in `identity.json`. Raw records: `/workspaces/kprog-raw/aotelidx/`.

For `post-BxGDlf`, P0x504 compares the unsigned 32-bit index against 10,
and P0x508 branches away when it is greater than or equal to 10.
P0x534 uses that same index times 64 in the destination address, which
then advances by 60 for a copy of at most 15 bytes. Its maximum byte
extent is 651 in a 4984-byte map. Previous B compared a masked temporary
at B2923 and retained the unbounded original index at B2955. The first
stock-checker refusal was at B2963: unbounded destination memory access.

The generator now fuses adjacent CMP and unsigned CS/HS immediate branches
for positive, non-power-of-two thresholds, retaining both the comparison
on the original operand and all NZCV updates. Power-of-two thresholds
retain their existing flag lowering: LLVM can lower their direct
comparison to a masked temporary. This implements design.md's faithful
ISA interpreter using the existing native comparison and branch.

| Request | Before | After | Processed instructions |
| --- | --- | --- | ---: |
| post-4PVpCs | accepted | refused | 2671 |
| post-BxGDlf | refused | accepted | 24896 |
| post-J5lN5l | accepted | accepted | 12345 |
| post-NVpahW | accepted | accepted | 1483 |
| post-Zr7Phr | accepted | accepted | 7846 |
| post-drFfWH | accepted | accepted | 1174 |

OTel accepted count: 5/6 in the retained ascalar record, 5/6 in this run. The named request changes
from 0/1 to 1/1. Before verdicts come from the retained ascalar record
published in `151601bade`, with production change `e1bc8f9c2d`.
All six after verdicts come from newly generated B, one stock-checker
load per program in this task's fourth Spark1 KVM guest.

Candidate 1's direct CS comparisons accepted `post-BxGDlf` and refused
`post-4PVpCs` at B3567. Candidate 2's empty-assembly threshold retained
that refusal at B3567. Candidate 3's volatile threshold retained it at
B3569. Each candidate accepted 5/6 OTel programs and has its own retained
verdict archive. The final candidate retains the prior lowering for
power-of-two thresholds and accepts 5/6. Two intervening generation
attempts stopped on missing build headers and header-path identity,
respectively; their records remain under `candidate4/` and `candidate5/`.

For `post-4PVpCs`, the final refusal is B3571: unbounded source memory
access, with 2671 processed instructions. Its newly generated B and
native proof have identical allocated sections and relocations to those
generated from task base `069092a5cdcb38a0878754a2dee9df4aabbd1907`.
`base-comparison.json` records the section hashes and relocation comparison.
That base generation was compared statically and was not loaded again.
The retained ascalar comparison and this task's starting source are
identified separately above. The named `post-BxGDlf` gains acceptance;
`post-4PVpCs` remains for the coordinator's census and separate task.

The host semantic check passed 676 observations of 32/64-bit immediate
and register comparisons, boundary values, branch decisions, and every
NZCV bit. Python syntax and diff whitespace checks passed. The production
change adds 11 lines and removes one across two files. `programs.tsv`
records each native input, metadata, B, proof object and verdict/log hash.
The result archives retain load logs, kernel identity and guest completion.

Next: coordinator all-program census on landed master.
