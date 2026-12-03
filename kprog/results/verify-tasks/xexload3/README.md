# Recoverable x86 reads, 2026-12-03 07:40:37Z

Production commit 0dfb182f7433a8621e0c722b020c5a6f2a2f02e1 is the landed form of 99d6c2d09fdb21322cefa283832661f6a84e00bf: Represent recoverable scalar MOV reads with kernel probe reads (39 production additions in two files). It follows design.md Boundary Rules: native memory operations require explicit lowering of their exception or fault behavior. The existing native_link x86_load_sites recovery rule selects MOV-family memory reads into GPRs other than RSP. B uses kernel probe reads at the original width and applies the recorded destination and fault behavior.

The 210 mapped scalar-memory refusals contain 168 recoverable reads, zero plain reads among the mapped refusing read sites, and 42 other native operations. This classification reconstructs the native linker's existing recovery rule. The retained native objects contain no installed exception-table sideband. programs.tsv preserves the classification per request; the other operations keep their separate diagnoses.

| Application | Before refused reads | Recoverable reads | Plain reads | After accepted | After refused | Load errors | Pending | Other operations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bcc | 2 | 2 | 0 | 2 | 0 | 0 | 0 | 0 |
| cilium | 24 | 24 | 0 | 5 | 19 | 0 | 0 | 5 |
| otel | 4 | 4 | 0 | 3 | 1 | 0 | 0 | 2 |
| tetragon | 46 | 46 | 0 | 32 | 14 | 0 | 0 | 0 |
| tracee | 92 | 92 | 0 | 17 | 75 | 0 | 0 | 35 |

At this snapshot, 168 of 168 requests have generated B, 0 have generation errors, 59 are accepted, 109 are refused, and 0 await a load. All 168 selected requests were refused in the input inventory. The retained pilot post-9830Es is counted once and was not loaded again. Application-wide counts belong to the coordinator census.

Verification-tool commit c6db3ef927932077af2c9cbe7b9507c483d222f9 supplied these loads. source-identity.json records its script hashes. Each load batch has a receipt with shared-tool hashes before and after and the exact request list. The first four loads completed before a missing inner-map directory stopped the initial guest; requests with no verdict resumed using /workspaces/kprog-raw/verify-baseline-20261202/inner, whose recorded shapes cover all 86 selected requests that need inner maps. Every completed checker load is preserved once.

52 completed generations from xexload2 were kept. The two-worker job's process group was stopped before landing removed its worktree; its two unfinished compiler requests resumed among 115 unfinished requests in the six-worker generation. Generation uses CPUs 8-19, the 3G guest uses CPUs 18-19 with two concurrent loads. Generation sources are recorded separately per request in programs.tsv; the original candidate and landed-master source identities are preserved. Raw logs and B objects remain in /workspaces/kprog-raw/xexload2/ and /workspaces/kprog-raw/xexload3/.

First checker refusal per application in request order:

| Application | Request | B index | Checker refusal | Processed |
|---|---|---|---|---:|
| cilium | post-1nhecH | B24040 | R3 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_ | 11157 |
| otel | post-4MUfKG | B30306 | R1 type=scalar expected=ctx | 1976 |
| tetragon | post-13aOPX | B3653 | R1 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_ | 4937 |
| tracee | post-0Zd0KG | B618 | R1 invalid mem access 'scalar' | 568 |

post-4MUfKG reaches B30306, bpf_tail_call#12, with R1=0 loaded from fp-184; the checker requires a context argument. Its retained excerpt is /workspaces/kprog-raw/xexload3/post-4MUfKG-context.txt. post-0Zd0KG reaches a u32 store at B618 with R1=116. post-13aOPX reaches bpf_probe_read_user#112 at B3653 with scalar R1. Their nearby register states are kept in the corresponding post-*-context.txt files in the same raw directory.
