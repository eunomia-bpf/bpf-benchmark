# Earlier Katran run x86_kvm_corpus_20261201_101610_579215

Started 10:16:10.58Z, failed 10:16:14.96Z (four seconds after the start). Frozen entry, Katran only, 1 sample of 10 s, stats on.

- suite status `error`, message `corpus suite reported errors` (metadata.json, details/progress.json); result.json: `skip_rejit: true`, `status: error`.
- details/apps/katran.json: `"error": "modprobe tunnel4 failed: modprobe: ERROR: could not insert 'tunnel4': Invalid argument"`, `baseline: null`, `post_rejit: null`, `selected_workload: xdp_pktgen`. The kinsn module `bpf_x86_native_lab` loaded fine (kinsn_modules.status ok).
- details/shim-logs is empty: no shim log exists because the app never started (the Katran runner's `modprobe tunnel4` precondition failed in the guest before any BPF program loaded).
- Return code: the make entry reports a non-zero rc for a suite error; the entry log that recorded the exact number was in scratch lost in the 13:36Z container restart, so the number is not retained.
- The later Katran runs on the same frozen entry (x86_kvm_corpus_20261201_131259_535375, image c26feb21d990) loaded the app and emitted verdicts, so the failure did not recur; its cause (the guest refusing `modprobe tunnel4` at that boot) is recorded as observed and not investigated further.
