cd /workspaces/repository
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/acensus16/extra-requests.tsv /workspaces/kprog-raw/acensus2/gen /var/tmp/kprog-tmp/acensus16-extra 2 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/acensus16/generate-extra.rc
