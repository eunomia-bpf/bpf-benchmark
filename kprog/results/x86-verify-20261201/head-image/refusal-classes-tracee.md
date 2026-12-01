# tracee: accepted 17 of 169 emitted verdicts; refusals grouped by verifier error

Source: `head-image/verdicts.json.gz`. The error line is the verifier line that ends the log; the B instruction is the last instruction line printed before it.

## scalar provenance: 127

- 127 x `R0 invalid mem access 'scalar'`
  - example program `tracepoint__raw` (type 17, source prog id 204); B instruction `17: (61) r2 = *(u32 *)(r0 +0)`; evidence `x86_kvm_corpus_20261201_143829_608812/details/shim-logs/kprog-verdicts/post-FWJgSO`

## R1 type=scalar expected=ctx: 5

- 5 x `R1 type=scalar expected=ctx`
  - example program `trace_sys_enter` (type 17, source prog id 216); B instruction `10775: (85) call bpf_get_stackid#27`; evidence `x86_kvm_corpus_20261201_143829_608812/details/shim-logs/kprog-verdicts/post-DRW6bj`

## math between map_value pointer and 1000000000 is not allowed: 5

- 5 x `math between map_value pointer and 1000000000 is not allowed`
  - example program `trace_ret_vfs_w` (type 2, source prog id 356); B instruction `18324: (27) r4 *= 1000000000`; evidence `x86_kvm_corpus_20261201_143829_608812/details/shim-logs/kprog-verdicts/post-t7hfL4`

## R1 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_: 4

- 4 x `R1 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_`
  - example program `trace_security_` (type 2, source prog id 317); B instruction `46667: (85) call bpf_probe_read_user_str#114`; evidence `x86_kvm_corpus_20261201_143829_608812/details/shim-logs/kprog-verdicts/post-LfbSoQ`

## R2 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_: 4

- 4 x `R2 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_`
  - example program `trace_security_` (type 2, source prog id 337); B instruction `2572: (85) call bpf_map_lookup_elem#1`; evidence `x86_kvm_corpus_20261201_143829_608812/details/shim-logs/kprog-verdicts/post-BGAWas`

## B generation: ValueError: 2

- 2 x `ValueError: unresolved PC-relative data instruction: cmp    BYTE PTR [rip+0x0],0x0`
  - example program `tracepoint__sch` (type 17, source prog id 254); B instruction ``; evidence `x86_kvm_corpus_20261201_143829_608812/details/shim-logs/kprog-verdicts/post-Mt2aDI`

## modified context pointer: 2

- 2 x `dereference of modified ctx ptr R5 off=96 disallowed`
  - example program `trace_do_sigact` (type 2, source prog id 469); B instruction `6406: (79) r3 = *(u64 *)(r5 +0)`; evidence `x86_kvm_corpus_20261201_143829_608812/details/shim-logs/kprog-verdicts/post-hA2pHC`

## access beyond struct (anon) at off 0 size 8: 2

- 2 x `access beyond struct (anon) at off 0 size 8`
  - example program `cgroup_skb_ingr` (type 8, source prog id 531); B instruction `38: (79) r1 = *(u64 *)(r1 +0)`; evidence `x86_kvm_corpus_20261201_143829_608812/details/shim-logs/kprog-verdicts/post-Kz5ys3`

## R1 max value is outside of the allowed memory range: 1

- 1 x `R1 max value is outside of the allowed memory range`
  - example program `trace_security_` (type 2, source prog id 313); B instruction `57074: (73) *(u8 *)(r1 +0) = r5`; evidence `x86_kvm_corpus_20261201_143829_608812/details/shim-logs/kprog-verdicts/post-FThtYp`

