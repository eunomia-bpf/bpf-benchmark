#!/usr/bin/env bash
set -euo pipefail

export RUSTUP_HOME="${RUSTUP_HOME:-/usr/local/rustup}"
export CARGO_HOME="${CARGO_HOME:-/usr/local/cargo}"
for p in /opt/virtme-ng/bin /usr/lib/llvm-18/bin /usr/local/go/bin /usr/local/cargo/bin; do
  [ -d "$p" ] && PATH="$p:$PATH"
done
for tc in /usr/local/rustup/toolchains/*/bin; do
  [ -d "$tc" ] && PATH="$tc:$PATH"
done
export PATH

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
CMD="${1:-list}"
TARGET="${2:-all}"

ALL_APPS=(katran bcc otelcol-ebpf-profiler cilium tetragon tracee)

corpus_slug() {
  case "$1" in
    katran) echo "katran" ;;
    bcc) echo "bcc/set" ;;
    otel|otelcol-ebpf-profiler) echo "otelcol-ebpf-profiler/profiling" ;;
    cilium) echo "cilium/agent" ;;
    tetragon) echo "tetragon/observer" ;;
    tracee) echo "tracee/monitor" ;;
    *) echo "Unknown app: $1" >&2; exit 2 ;;
  esac
}

make_target() {
  case "$1" in
    katran) echo "native-katran" ;;
    bcc) echo "native-bcc" ;;
    otel|otelcol-ebpf-profiler) echo "native-otel" ;;
    cilium) echo "native-cilium" ;;
    tetragon) echo "native-tetragon" ;;
    tracee) echo "native-tracee" ;;
    *) echo "Unknown app: $1" >&2; exit 2 ;;
  esac
}

resolve_apps() {
  if [ "$1" = "all" ]; then
    printf '%s\n' "${ALL_APPS[@]}"
  else
    printf '%s\n' "$1"
  fi
}

case "$CMD" in
  list)
    printf '%-24s %-34s %-16s\n' "APP" "CORPUS_TARGET" "VENDOR_BPF_TARGET"
    for a in "${ALL_APPS[@]}"; do
      printf '%-24s %-34s %-16s\n' "$a" "$(corpus_slug "$a")" "$(make_target "$a")"
    done
    ;;
  unit)
    cd "$ROOT"
    python3 -m unittest discover -s kprog/verify -p 'test_x86_*.py' -v
    ;;
  build-image-x86)
    make -f "$ROOT/kprog/perf/one-image/Makefile" image
    docker image prune -f >/dev/null 2>&1 || true
    ;;
  build-x86)
    for a in $(resolve_apps "$TARGET"); do
      echo "=== build-x86: $a ==="
      make -C "$ROOT/vendor/bpf" ARCH=x86 VMLINUX_BTF=/workspaces/.agent-state/kprog-ck/build-x86/vmlinux "$(make_target "$a")"
    done
    ;;
  build-arm64)
    for a in $(resolve_apps "$TARGET"); do
      echo "=== build-arm64: $a ==="
      make -C "$ROOT/vendor/bpf" ARCH=arm64 VMLINUX_BTF=/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux "$(make_target "$a")"
    done
    ;;
  check-x86)
    LOGS="${LOGS:-/workspaces/kprog-raw/apps-repro-x86}"
    mkdir -p "$LOGS"
    for a in $(resolve_apps "$TARGET"); do
      slug="$(corpus_slug "$a")"
      ts="$(date -u +%Y%m%dT%H%M%SZ)"
      log="$LOGS/${ts}-check-${a}.log"
      echo "=== check-x86: $a ($slug) -> $log ==="
      make -f "$ROOT/kprog/perf/one-image/Makefile" corpus \
        APPS="$slug" SAMPLES="${SAMPLES:-1}" WORKLOAD_DURATION="${WORKLOAD_DURATION:-10}" \
        BPFREJIT_CORPUS_BPF_STATS="${BPFREJIT_CORPUS_BPF_STATS:-1}" \
        CPUS="${CPUS:-0-7}" VM_CPUS="${VM_CPUS:-8}" VM_MEM="${VM_MEM:-32G}" \
        LOGS="$LOGS" > "$log" 2>&1
      run_dir="$(grep -o '"artifact_run_dir": "[^"]*"' "$log" | tail -n 1 | cut -d'"' -f4 || true)"
      echo "DONE $a run=$run_dir"
    done
    ;;
  timing-x86)
    LOGS="${LOGS:-/workspaces/kprog-raw/apps-repro-x86}"
    mkdir -p "$LOGS"
    for a in $(resolve_apps "$TARGET"); do
      slug="$(corpus_slug "$a")"
      ts="$(date -u +%Y%m%dT%H%M%SZ)"
      log="$LOGS/${ts}-timing-${a}.log"
      echo "=== timing-x86: $a ($slug) -> $log ==="
      make -f "$ROOT/kprog/perf/one-image/Makefile" corpus \
        APPS="$slug" SAMPLES="${SAMPLES:-3}" WORKLOAD_DURATION="${WORKLOAD_DURATION:-180}" \
        BPFREJIT_CORPUS_BPF_STATS="${BPFREJIT_CORPUS_BPF_STATS:-0}" \
        CPUS="${CPUS:-0-7}" VM_CPUS="${VM_CPUS:-8}" VM_MEM="${VM_MEM:-64G}" \
        LOGS="$LOGS" > "$log" 2>&1
      run_dir="$(grep -o '"artifact_run_dir": "[^"]*"' "$log" | tail -n 1 | cut -d'"' -f4 || true)"
      echo "DONE $a run=$run_dir"
    done
    ;;
  *)
    echo "Usage: $0 {list|unit|build-image-x86|build-x86|build-arm64|check-x86|timing-x86} [app|all]" >&2
    exit 2
    ;;
esac
