Completed census receipt; production sources unchanged.
Generation source: 10bc606d7d8e499568df55f2004dc3906a2ffda0.
New-load verification utility: c6db3ef927932077af2c9cbe7b9507c483d222f9.
Receipt: kprog/results/verify-census-x86/20261203T1140Z/.
0600Z accepted/loaded -> completed accepted/loaded:
BCC 20/25 -> 24/25; Cilium 33/64 -> 57/64; Katran 1/1 -> 1/1;
OTel 6/14 -> 12/14; Tetragon 19/116 -> 50/116; Tracee 17/167 -> 39/165.
Total 96/387 -> 183/385. Baseline 88/388 -> 183/385.
95 baseline refused-to-accepted; 87 since 0600Z; no accepted-to-refused transitions against baseline, 0600Z or 0800Z.
391 decisions: 183 accepted, 202 refused, 1 generation timeout, 2 loader errors, 3 without P.
Audited all 70 retained equivalences, both full-file hashes, loaded source identities and 317 unique new load attempts. No new loads for this receipt.
Original BCC losses post-12BpXc and post-hrK7nx were introduced by 5703027559f9294c387e51a8d321792429d81815 and repaired by 9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3. Both accepted here; 6822 processed each, stack 48.
Blockers: post-JnVyYp current generation timed out at 7200.1 seconds; its older 0600Z generation ended at packed-MIR llc-18 object emission with the configured 4096-byte stack limit exceeded. post-MbcWYu and post-xphN8u inherit loader rc=-9 without a checker verdict or termination explanation.
Exact next step: use groups.md to select one of the recorded refusal groups for a new single-problem task. For completion blockers, start from post-JnVyYp in generation.jsonl and post-MbcWYu/post-xphN8u in loader-records.jsonl and verdicts.tsv, then inspect the named retained generation and guest logs for the failed phase or rc=-9 origin before scheduling a load. No new loss requires bisection.
