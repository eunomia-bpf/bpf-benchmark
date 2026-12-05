# arm64 Tetragon map-offset instruction groups

The measured-cause step is complete for the fifteen named requests. The cohort remains 0 accepted / 15 refused before and after. Production changes, generations and loads are zero. Each retained verdict remains associated with its B generated at e5269a26719876276a0d0706dac846c272e3fd10 and its sregen2 load log. This receipt records current instruction evidence; the coordinator census owns application totals.

| Native site | Requests | Field reload in B | First refusal | Processed |
|---|---:|---|---|---:|
| generic_kprobe_process_filter + 0xaf8 | 14 | B1456 | B4391 | 2195 |
| execve_send + 0x7c8 | 1 | B515 | B3456 | 1426 |

The largest group loses an unconditional interval at P 0x4ec: exe.len is reloaded from mutable process_call_heap at value byte 25616. The current checker trace reads 9 at B1456, computes 9 - 10 = 0xffffffff at B1474, and takes the size-error path. P's existing comparison records an error and continues. P 0x9f8-0xa04 selects the zero-extended 32-bit offset 0xffffff80, visible at B4018. B4391 adds it to the map-value pointer. The second group has the same arithmetic at P 0x1bc, 0x6c8 and 0x7c8, using execve_msg_heap_map byte 6208.

The retained P proof objects match the two native layouts in amapmath2 byte for byte. All fifteen actual map shapes match amapmath3's ownership evidence: single-element per-CPU arrays with map flags 0. The initialization store of 4096 does not establish an invariant across a later reload when an independent writable map-FD holder may update the field. The source comparison supplies no map-size upper bound at the eventual addition. The recorded trace establishes the checker path, and does not claim an observed runtime execution of that path.

Consequently there is no proven source bound to carry at these sites under the recorded contract. The reload and integer arithmetic retain their semantics. No initializer-derived assumption, new comparison, clamp, mask or refusal was added. The standard checker and source application are unchanged. The design's faithful-interpreter requirement, kprog/docs/design.md line 134, is preserved.

`evidence.json` records both current instruction traces, native regions, map shapes and identities. `programs.tsv` names every retained B, canonical digest, raw object hash, P hash, source commit, refusal index and log hash. `record.py` validates the fifteen retained records and the current native instruction regions. `counts.tsv` records the cohort counts. All evidence was collected read-only from existing P, B and logs; no candidate B was generated, so there was no new bsame comparison or load claim. Raw disassembly and checker traces remain under /workspaces/kprog-raw/amapmath4/.
