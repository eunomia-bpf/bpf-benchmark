# Tetragon copy-loop state capture

The task reached its measured-cause endpoint. post-JJoagQ at candidate
21c6bd440b (following dec93c1916) retains its indexed processing-limit refusal.
The index still records exactly one ordinary load, from atetframe83. This task
performed one permitted logging-only diagnostic of the exact retained B and
zero ordinary loads, regenerations, comparisons, claims or verdict additions.
Verification source: c65d03ba6587a59916d4e33853e8757c12664b10.

The rotating level-6 capture allocated 1,073,741,823 bytes, retained all allocated
bytes, and returned the processing-limit line: 16,777,217 processed instructions
(limit 16,777,216), max_states_per_insn 1,407, total_states 288,796 and peak_states
17,307. The retained ordinary result reports stack 504 B and static frame 512 B.
The complete capture remains compressed under the raw directory named below.

The captured allocation contains 588,181 instruction visits across 2,265 B indices.
P0x19fc–P0x1a80 accounts for 505,042 visits. B262912–B263167 accounts for
492,852 visits; the next hottest 256-instruction range, B229888–B230143, has
19,320. B262946 maps exactly to P0x1a04, `ldr x11, [x20, x10]`, and has
35,134 visits. B262949 maps to P0x1a08, `str x11, [x0, x10]`, with 35,133 visits.

At B262946, R5 enumerates 511 concrete values from 0 through 4,080 in steps
of eight. At B262947 the destination base has 35 observed offsets, 607–641,
in the string_maps_hea map value. At B262949 the resulting destination has
4,115 observed offsets, 607–4,721. B262950 at P0x1a10 enumerates R3 from
8 through 4,088; B262952 at P0x1a14 enumerates R0 from 16 through 4,096.
Repeated induction and destination-offset enumeration in this copy loop is a
measured contributor to state growth. These counts describe the retained
rotating buffer, not the complete chronological checker trace.

BTF lines map every listed hotspot to a matching reconstructed generated source
line and then to the native instruction comment. Native disassembly confirms
load, store, x11=x10+16, x10=x10+8, cmp x11,x2 and the unsigned <= backedge.
The histogram includes both instruction-attached and separate register-state
records. instruction-evidence.json records exact ranges and example states;
analysis-summary.json records hotspots and B/P mappings. The original
histogram and full-state.log.gz stay in /workspaces/kprog-raw/atetframe85/.

The two prerequisite patches were restored for source mapping and their ten
focused tests passed. No production edit or landing was made. The worktree was
saved and removed at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe85-20261206T030500Z.
Tetragon post-JJoagQ accepted/refused remains 0/1; the overlapping frame group
remains 0/16. Other requests and applications keep their recorded verdicts.
The transfer server stopped after receipt of the completed capture.

Next: restore dec93c1916 then 21c6bd440b in the next task worktree and reduce
repeated induction enumeration at P0x1a04–P0x1a18 within the existing faithful
lowering. Preserve each source load/store, the native bound and unsigned
comparison, final register values, and the 4/2/1-byte tails. Regenerate only
post-JJoagQ, compare with its latest retained B using bsame.py, and claim/load/add
each changed B once. On a gain, land with wt.sh and handle the other fourteen.
The current processing-limit refusal blocks production landing.
