# Tracee loader-error follow-up verdicts

Run: `/workspaces/kprog-raw/xmisc/`; completed 2026-12-03T12:31:29.197915+00:00. This step obtains the two verdicts requested first by the xmisc prompt. Production changes: 0 lines. No generation or performance run was performed.

The host source commit is `7abe4729e982175b5371556b0655e9123a56a4f3`; the verification utility commit is `c6db3ef927932077af2c9cbe7b9507c483d222f9`. Both retained B objects were generated at `8057f7356d2db4a8a41edbfcddecb10fa30836e2`. records.jsonl gives each B hash, generation record, retained error, new verdict, and inner-map shape source. verification.sha256 records the loader, kernel and Python verification scripts used. The request rows and shape files retain the application metadata used for the loads.

| Request | Before | After | Last reported B index | Processed instructions | Stack |
|---|---|---|---:|---:|---:|
| post-MbcWYu | loader rc=-9, no verdict | refused: R3 invalid mem access 'scalar' | 43418 | 8046 | 384 |
| post-xphN8u | loader rc=-9, no verdict | refused: BPF program is too large | 96982 | 16777217 | 408 |

Each B received one verifier load in the requested 16 GB guest, sequentially with one worker and two vCPUs pinned to host CPUs 18-19. The initial guest invocation stopped while creating maps because the default inner-map directory lacked the request shapes. guest-preload-missing-inner.log preserves that exception; no B reached the checker in that invocation. load.sh sets the same recorded-shape directory as the retained census loads.

The original 1140Z census remains at 183 accepted / 385 checker verdicts, with 2 loader errors. Applying only these two follow-ups gives 183 accepted / 387 checker verdicts, with 204 refusals and 0 loader errors. The generation error and 3 requests without P remain as recorded in that census. counts.tsv preserves each application's before/after counts; these are an overlay on that census, not a census of newer concurrent master changes. The selected pair has 0/2 accepted before and 0/2 after, with 2 previously unknown checker verdicts resolved.

The one-line summaries were read before the adjacent register/branch excerpts. post-MbcWYu ends with `*(u64 *)(r3 +0) = r5`; the checker reports scalar R3. post-xphN8u ends at the stock processed-instruction limit. These verdict-only loads establish neither a P-side cause nor a B-side diagnosis; P instruction mapping remains open.

Next: continue with the Cilium packet pair post-3K6LOf and post-lPt6tY. Start from the 1140Z census decisions.jsonl and verifier logs, summarize with coordinator/tools/vlog.py, inspect register states and branches around each refusing B index, and map it to P. For the two new Tracee refusals, start from this receipt's refusal-excerpts.md and records.jsonl, then the retained artifacts.json and original request.native.o paths in requests.tsv. No additional load of these retained B objects is needed. The rest of the xmisc task remains open. This verdict batch has no blocker.
