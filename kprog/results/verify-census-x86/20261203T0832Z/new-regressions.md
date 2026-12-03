# New checker refusals in the fixed-source census

Current B source: d57162001f697cb24a308bca37e10b4653a12d4a. The 0600Z census records accepted B for each request below. Each current B was newly generated and loaded once with verification utility c6db3ef927932077af2c9cbe7b9507c483d222f9.

- post-nviD7W: B20095; R1 offset is outside of the packet; processed 4757; stack 280.
- post-VDKo39: B19231; R1 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_; processed 6848; stack 192.
- post-dvpaJS: B5963; R1 type=scalar expected=ctx; processed 331; stack 240.
- post-xJn0TD: B15405; R1 type=scalar expected=ctx; processed 358; stack 184.
- post-zTl1tu: B3906; R2 invalid mem access 'scalar'; processed 7982; stack 400.

The nearby checker states are retained in loss-register-states.txt. post-nviD7W reaches a byte load at packet offset 42 with packet range 42; its preceding branch compares a packet pointer against R7=0 after a kernel probe read. post-VDKo39 reaches bpf_probe_read_user with R1=0. post-dvpaJS and post-xJn0TD reach bpf_tail_call with R1=0 loaded from fp-192 and fp-144 respectively. post-zTl1tu reaches a u64 store with R2=0 loaded from fp-296.

The introducing commit for these new regressions has not been isolated. Historical isolation starts from the retained accepted source f129a8da515bdf01bbcb2f4152a954af43691d02, the completed earlier OTel outcomes at ad7187ab885bb6af0b451764251699956540106b, and current source d57162001f697cb24a308bca37e10b4653a12d4a. The later x86 generator changes are 4f5d3f461ed3bd84e105f6a0ef2f79b5fd26102c, 0dfb182f7433a8621e0c722b020c5a6f2a2f02e1 and 2345b1174dd80d65937e7192f6f29fe921c7aaf5. Their parent commits are cdcf5d696c5b4dd20cfa66de84441b68a5c24c65, 8006935dbe6c2253a037cfc608a7c00759b9eb23 and 3774f9a9a035422b610483c063c017ce9514299a respectively. Newly generated historical B supplies any required next load; retained B keeps its existing decision.
