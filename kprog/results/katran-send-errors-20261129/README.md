# Katran pktgen send-error attribution

Item (d) of the 2026-11-29T01:20Z a–e progress line in the 15:52Z block. This audit reads the two published x86 functional-check ledgers and ARM TCG Katran ledger. It changes no benchmark, image, flag, kernel, application, or production source.

Run `taskset -c 16,18 python3 kprog/results/katran-send-errors-20261129/review.py`. The report keeps every worker's raw pktgen output, checks that Current and Result describe the same counters, and counts each worker once. Successful packets, transmitter errors and measured XDP invocations remain separate.
