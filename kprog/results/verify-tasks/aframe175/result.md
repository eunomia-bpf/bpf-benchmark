Arm64 Tetragon generation collection aframe175

Collected the completed aframe167 cohort: 24/24 generations, 24 refusal verdicts, two first loads, 22 indexed retained verdicts, and zero pending requests. aframe167 committed its completed receipt as e493f984e4. This collection performs zero generation, zero claims and zero guest loads. Production changes: zero; no task worktree is needed for collection.

B generation source: 465f9495fad3d0695068ef58c4e1bc99cd1cd365, landed on master. Verification source: c65d03ba6587a59916d4e33853e8757c12664b10, landed on master. Each B keeps its generating commit, indexed context and own verdict. Both dispatched jobs were collected; generate.rc is 0 and driver.done records complete. The prior task removed its worktree. No background job is started by this collection.

The two first loads were post-fSeJSO: refused at B38282 after 16,777,217 processed instructions, enclosing P region 0x36c4; and post-vSeBHs: refused at B57112 after 3,751,536 processed instructions, enclosing P region 0x1d8c. first-loads.vlog.tsv summarizes both with coordinator/tools/vlog.py. vlog.tsv summarizes all seven distinct retained or first-load logs. No accepted request is generated or loaded here.

counts.tsv and request-sets.tsv compare the fixed aframe161 before set with the carried set and this completed cohort. The denominator is the original 349-request manifest. The earlier Tracee post-zL9Ezm acceptance is carried from aframe162/164; this cohort adds zero acceptances.

| Application | aframe161 before | After collection |
| --- | ---: | ---: |
| BCC | 23/23 | 23/23 |
| Cilium | 27/28 | 27/28 |
| Katran | 1/1 | 1/1 |
| OTel | 6/13 | 6/13 |
| Tetragon | 66/115 | 66/115 |
| Tracee | 136/169 | 137/169 |
| All | 259/349 | 260/349 |

first-refusals.tsv and instruction-evidence.json record all 24 requests with B identity, generating and verification commits, original P input, retained native proof, indexed load ownership, log identity, first refusal index, processed count and P region. The BTF source line maps to its preceding DWARF native label; line distances of 2, 12 or 13 are retained. The P value identifies the enclosing generated native region. It does not establish the exact native operation responsible for refusal.

The six measured groups are: B23802 / P 0xd90 (7 requests); B1532 / P 0x184 (5); B38282 / P 0x36c4 (2); B4192 / P 0xaf8 (8); B1437 / P 0x138 (1); B57112 / P 0x1d8c (1). The 22 interval or memory-typing refusals route to arange. The two requests sharing the processing-limit verdict at B38282 route to agenerr. The receipt records these measured conditions; it makes no compiler-correctness verdict about their cause. Programs refused for genuine semantic reasons remain refused.

Verification: all 24 selected keys exactly match the records; all generations completed on the pinned clean source; B file hashes match the generation records; read-only index lookups match every B/context and refusal with exactly one matching load; both actual-load claims were reserved and the 22 retained claims reused indexed verdicts; all 24 refusals have decoded native proof instructions. index-lookups.json preserves the read-only results. input-checksums.tsv pins the collection inputs. summarize.py reproduces the receipt from retained files without generation, claims or loads.

Exact next step: arange inspects post-vSeBHs at B57112 / P region 0x1d8c and the other interval groups in first-refusals.tsv; agenerr inspects post-fSeJSO at B38282 / P region 0x36c4 using its retained verdict and measured processing count. Any subsequent compiler change gets its own B comparison and first-load verdict; these verdicts stay recorded. Blockers: none. Background jobs requiring continuation: none.
