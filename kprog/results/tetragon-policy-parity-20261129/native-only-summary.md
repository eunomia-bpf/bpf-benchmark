Corrected native-only policy capture on unchanged image `4ac11a36f634`.
The frozen Tetragon check finished at 2026-11-29T01:49:51.831934+00:00. Application status is
`ok`; 288 native replacements completed, with 0 logged load failures.
The initial observer failed before capture (wrong libbpf symbol). The
corrected observer reattached to the same guest and captured five snapshots
before, during and after measured workers. This attempt has no baseline
counter capture, so it does not establish baseline/native parity.

The table uses only snapshots with workers present before and after each
capture inside the shim measurement-command interval. It excludes the
frozen warmup. Each delta uses the same policy map ID and its actual sample
times; these are observed subintervals, not whole-window event totals.

| Pinned policy | POST growth | Config-map hook names observed |
|---|---:|---|
| accept | 214323 | __sk_free, sk_alloc, sk_alloc_return, tcp_close, tcp_create_openreq_child, tcp_create_openreq_child_return, tcp_set_state |
| bpf | 0 | bpf_check, security_bpf_map_create, security_perf_event_alloc |
| connect | 567409 | tcp_close, tcp_connect, tcp_sendmsg |
| datagram | 214188 | __cgroup_bpf_run_filter_skb, __sk_free, sk_alloc, sk_alloc_return |
| datagram-518 | 998623 | __sk_free, ip6_output, ip_mc_output, ip_output, sk_alloc, sk_alloc_return, sk_filter_trim_cap |
| fd-install | 0 | fd_install |
| file-monitoring | 36 | security_file_permission, security_file_permission_return, security_mmap_file, security_mmap_file_return, security_path_truncate, security_path_truncate_return |
| follow-symlink | 10583 | security_inode_follow_link |
| monitor-kernel-modules | 0 | do_init_module, free_module, security_kernel_module_request, security_kernel_module_request_return, security_kernel_read_file, security_kernel_read_file_return |
| process-exec-elf-begin | 10 | security_bprm_creds_from_file |
| raw-syscalls | 6936276 |  |
| rawtp | 10 |  |
| security-socket-connect | 0 | security_socket_connect |
| syscalls | 0 | __x64_sys_mount |
| tty | 0 | tty_write |

The full per-CPU output-error map was also captured. In the corresponding
measured-worker snapshot intervals, generic-kprobe EAGAIN grows by 1,680,363
and generic-tracepoint EAGAIN by 5,303,674. Those are operation-wide error
counters, not errors attributed to each policy. Other counters and raw
CPU matrices remain in `native-only-review.json` and the raw archive.
No native-only defect, exact event parity or performance result follows
without the missing baseline observations.

`native-capture-2-raw.tar.gz` retains all closed case, observer and controller
records, including the failed initial observer. Every archived member was
compared directly to its original. The corrected full baseline/native
capture is running separately as PID 1874547; this report leaves item b open.

The closed original files were retired only after published archives and
every member were compared directly to the originals. Complete raw data
remain in the two capture archives; `closed-capture-retirement.json` maps
every retired path to its archive member. Live controller paths are now
archived; the review and diagnosis JSON files remain current.
