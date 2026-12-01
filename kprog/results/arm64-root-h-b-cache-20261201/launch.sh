cd /workspaces/repository
W=/workspaces/kprog-raw/arm64-root-h-b-cache-20261201
B=$PWD/.cache/qemu-arm64-root/artifacts/user/native-bpf/arm64/kprog-service
mv $W/results.tsv $W/results-part1.tsv; mv $W/run.log $W/run-part1.log; rm -rf /var/tmp/kprog-tmp/bch/work
setsid nohup taskset -c 8-23 python3 kprog/units/run_units.py run $W/requests-sorted.tsv --bundle $B --btf /var/tmp/kprog-tmp/bch/image-btf.bin --cache $W/cache --work /var/tmp/kprog-tmp/bch/work --results $W/results.tsv --workers 8 --clang /usr/lib/llvm-18/bin/clang > $W/run.log 2>&1 < /dev/null &
setsid nohup sh -c "while pgrep -f 'run_units.py ru[n]' >/dev/null; do echo \"\$(date -u +%H:%M:%S) \$(ps -eo rss,cmd | grep '[l]lvm-18/bin/clang\|[n]ative-link\|[p]acket-bounds' | awk '{s+=\$1} END{print s/1024, NR}')\" >> $W/memory-samples.log; sleep 10; done" > /dev/null 2>&1 < /dev/null &
