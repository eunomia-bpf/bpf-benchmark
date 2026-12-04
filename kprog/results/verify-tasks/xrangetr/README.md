# Tracee local-string range facts

Production: 10fd2f20c2fa79d046f7c936726c234f06ea0b42, preserve native local-string terminators in x86 byte-copy values, +125/-2 lines across two files. It follows design.md compilation step 2, specializing the faithful interpreter to P for the stock checker. Native must-zero facts survive proven non-overlapping writes; uncertain aliases, overlapping writes, frame changes and writing calls erase them. The original source reads and loop exits remain.

B at 90e86138fbf487e32b5a188780ee7c0bb29b5a74 accepts post-wupDSy: 127209 processed instructions, stack 416. The production patch is landed at 10fd2f20c2fa79d046f7c936726c234f06ea0b42. Each verdict keeps its actual generating commit in programs.tsv.

| Application and cohort | Before accepted | After accepted |
|---|---:|---:|
| Tracee, eight named requests | 0/8 | 1/8 |
| Tracee, named + affected + accepted control | 1/12 | 2/12 |

The expanded cohort adds post-2m5FnS, post-FThtYp, post-rgPk8n and accepted control post-q9evfW. Accepted losses: zero. BCC, Cilium, Katran, OTel and Tetragon have zero transformations from this patch. These are task counts; a current-master census supplies application-wide counts.

The scan covers 385 fixed-census entries: 383 retained P objects, eight selected Tracee transformations, 375 unchanged generated representations, and two generation-error entries without P (post-6o79DM, post-Sx01ES). All 12 cohort P proofs compare byte for byte. The 12 focused source-fact checks cover constants, aliases, overlapping writes, joins, frame bounds and alternate entries.

There are 16 actual first loads. Eight changed current-source B and five changed named candidate B were each claimed and loaded once. Three unchanged named candidate B reuse their current-source refusals. The additional cohort comparisons, claims and verdicts are in programs.tsv and the operation records. No unchanged B is loaded. Verification identities retain file, verify-b and kernel hashes; the verification files match 508fd438b146880fc4b7de0b44b8087745cb7257. The checker, P, kernel and performance settings have no changes.

causes.md gives the first B and P refusal instructions and the next facts to carry. Complete logs, contexts, source records and byte hashes accompany this receipt. Raw objects remain under /workspaces/kprog-raw/xrangetr/. setup-corrections.txt records the batch-script corrections; preliminary comparison attempts performed no claims or loads and were not added to the index. Checked-decision records contain the observations.
