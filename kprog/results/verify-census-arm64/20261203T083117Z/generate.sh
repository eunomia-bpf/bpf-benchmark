cd /workspaces/repository
while kill -0 1592132 2>/dev/null; do sleep 10; done
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
git rev-parse HEAD > /workspaces/kprog-raw/acensus18/generation-start-head
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/acensus18/retry-requests.tsv /workspaces/kprog-raw/acensus18/gen /var/tmp/kprog-tmp/acensus18 2 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/acensus18/generate.rc
