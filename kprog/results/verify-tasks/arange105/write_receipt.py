from pathlib import Path
import json, subprocess
R = Path('/workspaces/kprog-raw/arange105')
DEST = Path('/workspaces/repository/kprog/results/verify-tasks/arange105')
rows = json.loads((R/'records.json').read_text())
lookups = []
for row in rows:
    result = subprocess.run(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py',
                             'lookup', row['B'], row['context']], stdin=subprocess.DEVNULL,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    lookup = json.loads(result.stdout)
    assert lookup['verdict'] == 'refused'
    lookups.append(dict(request=row['request'], lookup=lookup))
(DEST/'indexed-verdicts.json').write_text(json.dumps(lookups, indent=2)+'\n')
text = '''Both first ordinary loads submitted by arange104 completed and were durably indexed before this receipt. B generated at 77d98816deb8778e3a6f41666b5448f9716484f4 for requests 3JT6pR and 7d0EC6 is refused: each reaches the stock checker's processing limit at B161639 after 16,777,217 processed instructions. The prior indexed refusals remain with their original objects. arange105 generated no B and performed no ordinary or diagnostic load.

Application counts before -> after: Tetragon 0/15 -> 0/15; Tracee 0/6 -> 0/6. Representatives 0/2 -> 0/2. The nineteen other requests remain ungenerated. No production change landed, so the post-landing generation condition was not reached.

The predecessor compared each newly generated representative with its retained arange101 B using bsame.py: both were different. Both vindex claims were reserved, and each B received its first ordinary load once, on Spark1 and Spark2 respectively. The corresponding archived identities validate the input archive, ten members, Image, verify-b and returned log hashes. verify_guest.py matches source at 77d98816de, whose latest kprog/verify change is c65d03ba6587a59916d4e33853e8757c12664b10. indexed-verdicts.json records read-only lookups of the completed refusals. This receipt copies the compressed checker logs, result JSON, request contexts and transfer identities without repeating either load.

Instruction evidence: B161639 is the 32-bit addition w8 += w1. BTF places it in generated line 8815, __a64_store_offset += ARM64_SIM_L_READ_REG(ARM64_X10), following the 32-bit source load at line 8812 and preceding the offset mask and 32-bit destination store. Native proof disassembly matches that destination store's width and operands at P0xbec, str w8, [x0, w10, uxtw], preceded by the corresponding load at P0xbe8. This is a semantic instruction mapping from BTF and the native proof, rather than an exact native label from rendered C. instruction-evidence.json retains the neighboring BTF records and native instructions for each request. This ordinary log measures the processing-limit location; the earlier arange103 visit histogram remains associated with its earlier B.

Each representative has 188,302 main instructions, a 432-byte main frame and a 24-byte helper frame (480 bytes combined after rounding). The preceding arange101 representative has 188,312 main instructions. Both new first verdicts remain refused at the processing limit.

Existing production commits remain unlanded and saved:
- 5ece513489: Group ordered arm64 stack release bytes in blocks of 32.
- 77d98816de: Cache unchanged arm64 tail-copy source representation and destination base.
The predecessor saved and removed its worktree at /workspaces/kprog-raw/worktrees-saved/kprog-arange104-20261206T022804Z. arange105 created no worktree and made no production changes. No timing or paper work ran.

Exact next step: take one diagnostic rotating state capture of retained 3JT6pR B generated at 77d98816de, with its existing refused indexed verdict retained. Histogram visits and sampled interval/state differences around the 4-byte tail-copy destination region B161498-B161680, including B161638-B161641 and native P0xbe8/P0xbec. Use that measurement to select the next semantics-preserving lowering change; restore the saved candidate stack in a fresh task worktree only when implementing it. Do not regenerate or repeat either ordinary load for this B. After a candidate gains on the two representatives and lands, generate the nineteen remaining requests from landed source, compare and claim changed objects, and load each eligible B once.

All generation, guest loads, collection and worktree cleanup from arange104 finished. Its upload-only server PID 349483 remains listening on port 19604; it has no pending verdict collection and belongs to the predecessor. No new background job runs for arange105. Raw receipt analysis: /workspaces/kprog-raw/arange105/. Blockers: none. This assigned step ends with both new first refusals and their instruction evidence recorded.
'''
for path in [DEST/'README.md', DEST/'result.md', R/'result.md',
             Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/arange105/result.md')]:
    path.write_text(text)
(DEST/'write_receipt.py').write_bytes(Path(__file__).read_bytes())
print('Receipt and result.md written; both retained refusals verified by index lookup.')
