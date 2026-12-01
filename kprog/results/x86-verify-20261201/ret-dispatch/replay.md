# Replay of the return-dispatch change in the guest, 2026-12-01

Image `sha256:ec7a49bad10b6ade57dcdb65d8269f6db396045c79ec41deaae843f6cab8a517`, built from master c3d6e7d1fc (contains bfbe5b3373) with the recipe of 8e01cab36c4c; the staged service files equal the repository files; all 112 native P objects equal the d295 manifest and all 119 staged P files are unchanged. The exclusive image lock could not be taken: check pid 54961 holds it shared, so the build ran without it and wrote its tar outside the canonical `.cache` file (the Tracee/Katran run keeps loading 8e01cab36c4c). Guest on CPUs 8-11 (4 vCPU, 16 GB), frozen entry, one 10 s sample, apps `bcc/set` then `tetragon/observer`.

## BCC (run x86_kvm_corpus_20261201_074252_835666): 19 of 25 pass (18 before)
`sched_switch` (previously `499: call unknown#-1`) passes. Remaining refusals unchanged: `inet_sock_set_state` (LEA then load, ctx), `tcp_v4_connect_ret` and `tcp_v6_connect_ret` and `block_rq_insert/issue/complete` (group 2).

## Tetragon (run x86_kvm_corpus_20261201_074552_118429), still running pid 1378068, log /var/tmp/kprog-tmp/x86verify/check-g2/logs
13 verdicts at 08:29Z, 0 pass, 0 `call unknown#-1` (the pre-change run had 1 in its first 13); the 12th program of the earlier run (`invalid func unknown#-1`, 3469) now stops at `R8 invalid mem access 'scalar'` (group 2). The other generic_kprobe_actions and generic_retkprobe_actions requests are still behind in the order; the full tally is not in yet. `event_execve` took 26 minutes to fail in llc (group 6), which is why the replay is slow.
