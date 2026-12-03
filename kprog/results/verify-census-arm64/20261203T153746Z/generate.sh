cd /workspaces/repository
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
git rev-parse HEAD > /workspaces/kprog-raw/acensus19/generation-start-head
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/acensus19/requests.tsv /workspaces/kprog-raw/acensus19/gen /var/tmp/kprog-tmp/acensus19 1 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/acensus19/generate.rc
