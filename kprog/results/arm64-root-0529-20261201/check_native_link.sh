#!/bin/bash
# Run the root's aarch64 native-link under qemu-user in the same mode the guest uses (--mode kernel) on one entry symbol of each of
# katran and bcc entry symbols; the input is the root's host-built proof object (kernel mode requires one). Usage: check_native_link.sh ROOT SCRATCH
set -u
ROOT=$1; T=$2; install -d "$T"
N=$ROOT/artifacts/user/native-bpf/arm64
run() { # app obj symbol
  qemu-aarch64-static -L "$ROOT" "$ROOT/usr/local/bin/native-link" --input "$N/$1/$2.$3.proof.o" --symbol "$3" --output "$T/$1.$2.$3.kernel.bin" --mode kernel > "$T/$1.$2.$3.log" 2>&1
  echo "$1 $2 $3 exit=$? blob_bytes=$(stat -c %s "$T/$1.$2.$3.kernel.bin" 2>/dev/null || echo none)"
}
run katran xdp_root xdp_root
run katran healthchecking_ipip healthcheck_encap
run bcc capable kprobe__cap_capable_entry
run bcc vfsstat fentry_vfs_read
