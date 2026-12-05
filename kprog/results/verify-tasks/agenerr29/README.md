# Arm64 Tracee comparison-loop planning

Candidate `ca96bc3976` accumulates every matching disjoint two-byte comparison region instead of returning after the first region. The final address destination follows its native register allocation. Each region carries its own local counter bound. The changed matcher recognizes P 0xc20, P 0xce4 and P 0xe68 in post-BYpc61.

Each region passed 128 instruction-level comparison cases covering all loop registers, NZCV flags, ordered byte reads and native exit PC (384 cases total). Four matcher exclusions passed. The new production patch has 8 insertions and 3 deletions in kprog/verifier_shaping.py, plus one freeze-open row. Restored predecessors: 00cfbc653a, 2e9e5a282c and a247d5b508. No production change has landed.

Tracee named-request acceptance: 0/3 before, 0/3 after. All three generations completed with exit 0. Each B differed from its retained predecessor, acquired a first-load index claim, and received one ordinary stock-checker load. Each was refused after 16,777,217 processed instructions. Stopping instructions: post-BYpc61 B5204, post-JKA8lH B5204, post-xKDiTz B30212. Stack depths: 464+0, 464+0, 472+0 respectively. Returned input/image/checker identities and member hashes were checked; the three verdicts were added to the shared index. Earlier verdicts remain associated with their B.

One permitted state-capture diagnostic on the changed post-BYpc61 B is running separately from its indexed refusal. Its archive, histogram and source mapping will remain under /workspaces/kprog-raw/agenerr29/. The ordinary load pipeline is complete and its transfer server stopped. Diagnostic PIDs and the estimated completion time appear in summary.json and result.md.

Generation source: ca96bc3976f8f4ea7bccd3fdfef234095b511b2b. Verification source: c65d03ba6587a59916d4e33853e8757c12664b10. Raw records and logs: /workspaces/kprog-raw/agenerr29/records.json and results/.
