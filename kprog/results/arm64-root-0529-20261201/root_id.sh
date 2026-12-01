#!/bin/bash
# Root id: sha256 of the sorted per-file sha256 list of everything this root replaces or adds to root h
# (P objects/proofs/manifests, native-link, loader, shim, module, guest init, qemu-run.sh, framework files).
# Usage: root_id.sh ROOT OUT_LIST
set -eu
ROOT=$1; OUT=$2
cd "$ROOT"
{ find artifacts/user/native-bpf artifacts/kinsn workspaces/repository/runner/__init__.py workspaces/repository/runner/config workspaces/repository/runner/libs \
    workspaces/repository/runner/suites workspaces/repository/runner/assets workspaces/repository/corpus/driver.py workspaces/repository/corpus/config \
    workspaces/repository/corpus/inputs workspaces/repository/micro/catalog.py workspaces/repository/micro/driver.py workspaces/repository/micro/config \
    -type f -not -path '*/__pycache__/*'
  printf '%s\n' usr/local/bin/native-link usr/local/lib/bpfrejit/libnative_loader.so usr/local/lib/bpfrejit/libbpfrejit_shim.so qemu-init qemu-run.sh
} | LC_ALL=C sort | xargs -d '\n' sha256sum > "$OUT"
wc -l < "$OUT"
sha256sum "$OUT" | cut -c1-12
