# Hotspot auxiliary stack read analysis

The retained perf_unwind_hotspot native proof has SHA-256 4e3f34ddc272436d1de6e2244506f28ebf993b81e6d9f7479ea9d781beec7109. Both the vfsmall17 and scalar20 copies have this hash.

The committed read-cells.py diagnostic records 6915 incoming states, 52 read offsets, and 5 aligned written offsets with no corresponding native read. It records zero unknown read sites. The complete offset sets are in hotspot-cells.json.

The existing vfsmall19 readset.patch retains auxiliary representatives for possible native reads and keeps every representative when a read address is unknown. This is the next frame-size candidate for the retained -528 stack refusal. Stock checking of newly generated B remains pending.
