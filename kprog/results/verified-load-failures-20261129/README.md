# ARM verified-path native load failures

Item (e) of the 2026-11-29T01:20Z progress line in the 15:52Z coordinator block. This review follows the recorded `trace_ptrace` and `tail_ipv4_ct_ingress` failures through their published nested service archives. It preserves the B verification outcome, native upload outcome and application lifecycle as separate observations.

Run `taskset -c 16,18 python3 kprog/results/verified-load-failures-20261129/review.py`. The script streams the published outer archive parts, opens the nested service/request archives in memory, and records the selected receipts and complete request file inventory. The existing archived sources and products stay in place. Current image and benchmark settings stay as recorded.
