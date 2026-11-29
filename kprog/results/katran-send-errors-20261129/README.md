# Katran pktgen send-error attribution

Item (d) of the 2026-11-29T01:20Z a–e progress line in the 15:52Z block. This audit reads the two published x86 functional-check ledgers and ARM TCG Katran ledger. It changes no benchmark, image, flag, kernel, application, or production source.

Run `taskset -c 16,18 python3 kprog/results/katran-send-errors-20261129/review.py`. The report keeps every worker's raw pktgen output, checks that Current and Result describe the same counters, and counts each worker once. Successful packets, transmitter errors and measured XDP invocations remain separate.

The executed recipe `dac09fbb8` produces these results. Each row contains all four workers; all worker commands returned zero and both phases used identical recorded configurations.

| Check / phase | Successful packets | Transmit errors | XDP invocations |
|---|---:|---:|---:|
| x86 `221050_977397`, eBPF | 22,358,682 | 36,221,297 | 22,358,682 |
| Same check, native | 20,617,969 | 35,832,466 | 20,617,969 |
| x86 retry `224324_670740`, eBPF | 20,525,967 | 41,024,964 | 20,525,968 |
| Same retry, native | 22,587,908 | 39,628,619 | 22,587,908 |
| ARM TCG `000014_316916`, eBPF | 2,056,396 | 7,564,497 | 2,056,397 |
| Same ARM check, native | 2,400,083 | 7,218,486 | 2,400,084 |

The retained ledgers identify both x86 checks as image `4ac11a36f634` and ARM as `43f4b317480f`. Each installed its Katran native entry once, with zero recorded native-load failures. These named checks have different totals from the coordinator's quoted 27.9M/27.6M pair; that quotation is not silently substituted for a measured row.

The counter belongs to the transmitter. The frozen [Katran workload](../../../runner/libs/app_runners/katran.py#L743) drives four pktgen workers, with `count 0`, `delay 0`, `burst 1`, `clone_skb 0`, `!SHARED` and `xmit_mode start_xmit`. In [pktgen.c](../../../vendor/linux-framework/net/core/pktgen.c#L3648), `netdev_start_xmit` returning `NETDEV_TX_OK` increments successful packets. `NET_XMIT_DROP` or `NET_XMIT_CN` increments errors; unexpected transmit returns also increment errors. `NETDEV_TX_BUSY` alone retries without incrementing this error counter. A worker's Current and Result sections repeat the same cumulative counter; adding both would double it.

The peer veth forwarding path supplies a concrete pre-XDP loss mechanism. [veth_xdp_rx](../../../vendor/linux-framework/drivers/net/veth.c#L312) returns BUSY when the peer receive ring is full. [veth_xmit](../../../vendor/linux-framework/drivers/net/veth.c#L387) converts that into `NET_XMIT_DROP` when the transmitting queue has no qdisc queue; other forwarding/backlog drops also return DROP. The peer's receiver NAPI later calls [bpf_prog_run_xdp](../../../vendor/linux-framework/drivers/net/veth.c#L819). That later program action or XDP exception is not propagated back as the original producer's `start_xmit` return code.

The observations match this distinction: measured XDP invocations track successful pktgen packets to within one invocation, not successful packets plus millions of errors. The extra one is retained as observed. This supports transmitter-side loss before XDP entry under the frozen offered load, with substantial loss present on the eBPF control as well. The counter is not evidence of native loader or Katran execution failures. Native processing time can still affect receiver queue pressure; neither equal drop rates nor complete behavioral parity is inferred.

No retained per-drop-site trace separates full-ring/noqueue drops from the other pre-XDP forwarding/backlog causes. The attribution stops at that boundary. No application-specific native bug or common-path repair is established here, and no workload reduction, zero-error requirement, new gate, or image change is introduced. All original results remain retained.

The same offline audit now includes retained Spark hardware runs 8 and 9 (`spark.py`, recipe `54997e151`, full counters in `spark-run8-9.json`). All four cases are app ok, each has one native installation and no recorded native-load failure; both phases use identical worker configurations and retain all twelve workers (three samples × four).

| Run / stats | Successful packets eBPF / native | Transmit errors eBPF / native |
|---|---:|---:|
| 8 / 0 | 1,707,683,518 / 1,730,633,928 | 3,477,757,139 / 3,560,399,361 |
| 8 / 1 | 1,153,208,119 / 1,447,464,271 | 4,414,470,364 / 3,763,496,498 |
| 9 / 1 | 448,389,683 / 774,398,240 | 5,229,545,234 / 4,673,978,833 |
| 9 / 0 | 1,504,958,049 / 1,547,116,285 | 3,666,889,093 / 3,751,761,266 |

For stats on, XDP invocations differ from successful packets by 0/+1 in run 8 and 0/0 in run 9 (eBPF/native). Stats off provides no execution-count comparison. These hardware cases reinforce the transmitter-side distinction above; they do not establish an exact drop site or equal queue pressure. The frozen offered load remains unchanged.
