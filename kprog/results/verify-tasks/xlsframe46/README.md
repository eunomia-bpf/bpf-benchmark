# xlsframe46 continuation: packed-tag scalar producers

Session xlsframe47 continued worktree xlsframe46 at 16674896f6ba169a567e53c90be719694fe87c5b. Tracee request `post-LSEu4v`: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Production changes, B generations, comparisons, claims, loads and landings: zero. The retained xlsframe43 B keeps its indexed refusal at instruction 139065 after 9434 processed instructions. Its verification source is 7a8d11b55502d451e10b9d29558e1a1c09f3d059 and MIR source is 319e44c1fe761d51f2c91a1fc41f5b74979a23fc.

The corrected analysis pairs each reaching payload store with the first subsequent write that changes its own packed four-bit tag, skipping writes that preserve that nibble. It handles `zext nneg` and zero upper bits of masked/select tag producers. All 53 non-null stores among the 318 distinct reaching stores have a matched tag update. The full-function scan of all five cell/tag pairs finds zero unpaired tag definitions that can supply stack tag4, zero later conflicting tag updates for a reaching payload, and zero escaping payload-cell uses. Source graphs, store matches and counts remain in offset-graph.json.gz. The predecessor scan and all experiment scripts remain in the evidence archive.

Under the stack-tag condition, the full-width scalar producer is exactly zero at four loads:

| Source block | Private cell | Full-width scalar | Interval |
| --- | --- | --- | --- |
| 49249 | %1005 | i64 0 | [0,0] |
| 52404 | %1002 | i64 0 | [0,0] |
| 54668 | %1011 | i64 0 | [0,0] |
| 57851 | %1010 | i64 0 | [0,0] |

The acyclic paired graph closes these branches through null payload stores, excluded nonstack tags, matching phi arms and copies of the earlier closed cells. This statement is conditional on tag4; nonstack payloads remain their original values. check-offset-graph.py independently traverses every closed branch, checks all edges, detects cycles, checks source identity, and confirms the four singleton sets {0}. It passes.

The six loads in blocks 43940, 41077, 39631, 22724, 22744 and 23122 all read %1001 and remain open. The conservative graph retains 1015 unresolved tag/payload pairs over 37 distinct payload producers: 34 pointer selects and three integer-to-pointer constructors. These are analysis obligations, not feasible-path counts. The three constructors use only two full-width arithmetic roots, %4044 and %121472. Their 15-node integer graph ends at four ptrtoint operands, two original full-width addition operations involving volatile %1270, and one `load i64` from private cell %2. integer-producers.json.gz retains those definitions and the original volatile input definition. One concrete open source pair is the %997 tag nibble at block3982 with constructor %4046; another is payload %4387 at block4383, whose selected pointer flows through %4384 and private cell %1020. No equality or interval for the two final stack-tag sums has been established.

The original payloads, original volatile %1270, and original shift input remain unchanged. No changed B exists to compare or load. No semantic defect in P is established. No freeze opening or production landing was needed for this measured-cause record.

Reconstruction: extract-ir.py rebuilds the retained entry graph from `/workspaces/kprog-raw/xlsframe34/fix/trusted_x86.bpf.before.mir.gz`; its archive SHA256 is 71159525853e90b6bc13292a4fa05c0132cfd8617323e0fff4adeccc62f808bb. Run cell-offset.py, offset-graph.py, integer-producers.py, then check-offset-graph.py in a fresh task worktree, updating their worktree/scratch paths. These operations inspect retained source only.

Exact next step: retain the four closed i64-zero producers and reconstruct %1001's six producers with tag/phi predecessor constraints and paired stack-payload loads. Begin with %4387/%4385 and cell %1020, then the %4044/%121472 arithmetic roots, preserving %1270 and the original load from %2. Carry the full-width scalar through both stack-tag sums and prove equality plus interval bounds before changing the shift input. Recolor and compile only that candidate; compare with xlsframe43 using bsame.py; claim and load only a different B once. A gain proceeds to frame_allocation integration, its own gen.py verdict and landing.

No background jobs or pending claims remain. The worktree is archived and dropped. cleanup.json records rebuildable intermediate removal; retained raw evidence and the original MIR archive remain on /workspaces. No timing or paper work was performed.
