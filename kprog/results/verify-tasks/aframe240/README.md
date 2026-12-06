Recover full-run instruction counters for post-HZ4h1r

Named request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.
Retained candidate: 141536d2258ca6e536d6f09480e259a016813ba7 (unlanded). Its indexed refusal remains B28937 after 16777217 processed instructions, frames 464 + 32 B.

Read predecessor final-instruction-evidence.json once: coverage false, zero visits, zero distinct sites and no histograms. Read relay aframe237-4: exit 0, remote worker PID 2038832. diagnostic-setup3/guest.log records an I/O error at guest-diagnostic.sh line 23 while installing the histogram trigger, before B was loaded. The predecessor transfer server 344888 and collector 345567 are gone. No top-visit sites can be inferred from these counters.

Prepared aframe240 recovery: exact trigger error capture, guarded installation of three histograms (131072 entries, with a 65536-entry fallback exceeding all 36002 mapped instruction indices), unchanged B/Image/checker identity assertions, original map context and a 16 GiB guest. Diagnostic setup attempts which cannot install all counters stop before loading. Scripts passed Python compilation and shell syntax checks; the local transfer endpoint returned HTTP 200. No production source change or worktree was created. No freeze opening was needed.

Collected recovery diagnostic; full-run coverage not established.
No-load capability inspection: {
  "no_B_load": true,
  "files": {
    "dispatch-trigger-available.txt": "# Available triggers:\n# traceon traceoff snapshot stacktrace enable_event disable_event\n",
    "config.txt": null,
    "minimal-attempts.txt": "hist:keys=idx\nrejected\nhist:keys=common_pid\nrejected\ntraceon\naccepted\n",
    "minimal-errors.txt": "",
    "trigger-final.txt": "traceon:unlimited\n",
    "done": "setup inspection completed; no B load\n"
  }
}
{"full_run_coverage_validated": false, "counted_visits": 0, "distinct": 0, "events": {}, "probe_misses": {}, "histogram_drops": {}}
Relay state: {"1": {"rc": "0\n", "out": "2039373\n"}, "2": {"rc": "0\n", "out": "worker.pid 2039373\n\nworker.log diagnostic uploaded 0\n\nguest.log /bin/sh: 0: can't access tty; job control turned off\n# mount -t proc proc /proc; mount -t sysfs sysfs /sys; mount -t tmpfs tmpfs /run; mount -t tmpfs tmpfs /tmp; mount -t tmpfs tmpfs /var/tmp; mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces; mkdir /tmp/diag; mount -t 9p -o trans=virtio,version=9p2000.L,access=any diag /tmp/diag; ulimit -l unlimited; insmod /artifacts/kinsn/bpf_arm64_native_lab.ko; export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b; sh /tmp/diag/guest-diagnostic.sh; echo DIAGNOSTIC_STATUS:$?; unset LD_PRELOAD; echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger\n/tmp/diag/guest-diagnostic.sh: 26: printf: printf: I/O error\n/tmp/diag/guest-diagnostic.sh: 26: printf: printf: I/O error\n/tmp/diag/guest-diagnostic.sh: 26: printf: printf: I/O error\nDIAGNOSTIC_STATUS:1\n# [    1.549120] sysrq: Power Off\n[    1.552287] reboot: Power down\n\ncounters/trigger-attempts.txt hist:keys=idx:size=131072:sort=hitcount\nhist:keys=idx:size=131072\nhist:keys=idx:size=65536\n\ncounters/trigger-errors.txt \ncounters/done absent\ndone uploaded\n\n"}}

Counts before -> after: named Tracee 0/1 -> 0/1; Tracee 139/169 -> 139/169; arm64 263/349 -> 263/349. Application totals are the supplied census values; no census was run. No retained verdict was changed.

Exact next step: Read inspection-summary.json and inspect/counters/dispatch-trigger-available.txt. Use only a collection method supported by the unchanged guest kernel, preserving any diagnostic already run; collect all instruction visits before selecting a compiler change.

Background PIDs: {"server": "361220", "collector": "363200"}. The current finite collector inspects an arriving capability archive, commits the receipt and stops only server PID 361220; at its 20-minute deadline it records the timeout and also stops that server. Raw archives: /workspaces/kprog-raw/aframe240/aframe240[-inspect]-diagnostic-result.tar.gz. Expected inspection response: within 1-3 minutes after relay startup; remote PID/log: /home/yunwei37/kprog-verify/aframe240-inspect/worker.pid and worker.log. The earlier histogram recovery has completed; all three trigger specifications returned I/O error before B was loaded, and tracefs error_log was empty.
Blocker: full-run counters are unavailable until relay execution and successful histogram setup.
