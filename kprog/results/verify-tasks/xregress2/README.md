# Five x86 typed-stack regressions closed

Fresh B generated at 5739cefd1a999ac39414e20bda520ae816fba857 received five stock-checker acceptances. The run is /workspaces/kprog-raw/xregress2/. Each request was generated once and loaded once, using verification utility commit c6db3ef927932077af2c9cbe7b9507c483d222f9. The generator contains f1204c09b0413a27c1fa8d799b6cd8852dec0db9, which preserves typed RSP loads before scalar probe-read lowering. The predecessor bisection in ../xregress/ identifies 0dfb182f7433a8621e0c722b020c5a6f2a2f02e1 as the introducing commit for all five losses.

| Application, named requests | 0800Z census accepted / loaded | This run accepted / loaded |
|---|---:|---:|
| Katran | 0/1 | 1/1 |
| OTel | 0/4 | 4/4 |
| Total | 0/5 | 5/5 |

Accepted requests: post-nviD7W, post-VDKo39, post-dvpaJS, post-xJn0TD and post-zTl1tu. The before counts select these requests from the d57162001f 0800Z census; application-wide counts remain with the coordinator census. This session changes records only.

vlog-summary.tsv is the first view of each checker log and records processed instruction counts. verifier-logs/ contains the five complete compressed logs and loader decisions. points.jsonl records source identity, compiler hashes, native P and metadata hashes, B hashes, inner-map shape hashes and verdict hashes. Verification source and loader hashes agree before and after loading. Two generation workers used CPUs 8-19; one guest used 3 GiB, two vCPUs on CPUs 8-9 and two loader workers. Existing recorded inner-map shapes were used.
