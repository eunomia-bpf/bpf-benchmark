cd /workspaces/repository
W=/workspaces/kprog-raw/arm64-root-h-b-cache-20261201
B=$PWD/.cache/qemu-arm64-root/artifacts/user/native-bpf/arm64/kprog-service
for app in tetragon tracee katran cilium bcc otel; do
  IFS='	' read -r isa a entry native meta label <<< "$(grep -m1 "	$app" $W/requests.tsv)"
  d=$(dirname $meta)
  rec=$(python3 -c "import json;print(json.load(open('$d/cache.json'))['key'])")
  k=$(python3 kprog/units/run_units.py key --bundle $B --native $native --entry $entry --meta $meta --btf /var/tmp/kprog-tmp/bch/image-btf.bin 2>&1 | tail -1)
  echo "$app $entry recorded=${rec:0:16} computed=${k:0:16} inrootcache=$(ls .cache/qemu-arm64-root/artifacts/user/post-b-cache/$k 2>/dev/null | wc -l)"
done
