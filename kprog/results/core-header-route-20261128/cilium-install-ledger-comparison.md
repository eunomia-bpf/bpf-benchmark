# Cilium135→99 install-event accounting

Followed coordinator2026-11-28T20:17Z supplement to15:52Z. Compare31f611e1374d actual13:36case withc441ba317cc9 actual19:52case; all original/native event IDs and source hashes are retained in cilium-install-ledger-comparison.json.

Both contain the same29 observed original BPF identities (kernel name,type,tag,xlated length), spanning21 kernel names. All29 current identities were installed before measurement started. Every one of the99 current application-name BPF_PROG_LOAD attempts has a matching original/native terminal replacement. No missing observed original identity or refused native installation accounts for the36-event difference.

|kernel name|old loads/installs|current loads/installs|difference|
|---|---:|---:|---:|
|cil_from_host|9|6|3|
|cil_from_netdev|9|6|3|
|cil_host_policy|9|6|3|
|cil_to_host|9|6|3|
|cil_to_netdev|9|6|3|
|cil_xdp_entry|2|1|1|
|tail_drop_notif|11|8|3|
|tail_handle_ipv|22|16|6|
|tail_handle_sna|9|6|3|
|tail_no_service|8|6|2|
|tail_nodeport_n|18|12|6|

The other10 name classes have equal multiplicities. Exact29 identity rows disambiguate truncated kernel names and retain per-event original/native IDs, line numbers and times. The three measured active native programs correspond to the same original-identity multiset in both runs:two cil_from_contai entries andone cil_to_netdev. Existing packet-to-entry evidence is retained separately.

Old135 replacements allprecede158.30s measurement start. Current64 precede141.98s start,1occurs during141.98–152.36s,34occur after it. Those later events repeat identities already present before measurement. The total counts reflect different repeated agent load activity, rather than different observed program inventories. The exact asynchronous agent regeneration trigger is not recorded and is not claimed.

This accounts for which program identities and repeated application loads changed. It does not prove byte-identical metadata or every dynamic path/event. Other named/unnamed capability probes remain explicitly reported outside the app-name accounting; no all-probe coverage claim or performance conclusion is made. Tracee guest255 remains unresolved, so this is not rotate readiness.
