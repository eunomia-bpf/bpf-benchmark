#!/bin/bash
set -euo pipefail
cd /workspaces/repository
R=/workspaces/kprog-raw/verify-fix-scalar5-20261202
exec 9>/workspaces/.agent-state/kprog-lanes/locks/generator
flock -s 9
make -q -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds
git diff --exit-code HEAD -- kprog/x86/micro-prog/x86_abi.py
bash kprog/results/verify-fix-20261202/vfscalar5/run.sh build-unlocked
python3 kprog/results/verify-fix-20261202/vfscalar5/requests.py prepare
python3 - <<'PY'
from pathlib import Path
r=Path('/workspaces/kprog-raw/verify-fix-scalar5-20261202');rows=r.joinpath('requests.tsv').read_text().splitlines()
posts={'post-0s9h2j','post-9QcPeN'}
r.joinpath('push-affected.tsv').write_text('\n'.join(l for l in rows if l.split('\t')[2] in posts)+'\n')
PY
taskset -c 8-15 python3 kprog/verify/gen.py "$R/push-affected.tsv" "$R/gen-before" /var/tmp/kprog-tmp/vfscalar5-before 2 < /dev/null || { rc=$?; echo "generation exit $rc; loading completed requests" >&2; [ "$rc" -eq 1 ] || exit "$rc"; }
mkdir -p "$R/v-before"
REQ="$R/push-affected.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-15 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 2 "$R/gen-before" "$R/v-before" > "$R/v-before.log" 2>&1 < /dev/null
flock -x 9
echo acquired > "$R/push.lock"
# The PUSH handler already records the saved value and its tags. Give its
# stack destination the same ghost-cell enumeration as other 64-bit stores.
python3 - <<'PY'
from pathlib import Path
p=Path('kprog/x86/micro-prog/x86_abi.py');s=p.read_text();old='''            pointers[at] = pointer
            stored_out.add(at if type(alias[rsp]) is int else None, loaded_tags(args[0]) if decode.is_mem(args[0]) else tag_of(args[0]))'''
new='''            pointers[at] = pointer
            if stack_value_offsets is not None and size == 8:
                stack_value_offsets.add(at if type(alias[rsp]) is int else None)
            stored_out.add(at if type(alias[rsp]) is int else None, loaded_tags(args[0]) if decode.is_mem(args[0]) else tag_of(args[0]))'''
assert s.count(old)==1
p.write_text(s.replace(old,new))
PY
git diff -- kprog/x86/micro-prog/x86_abi.py > "$R/push.patch"
taskset -c 8-15 python3 kprog/verify/gen.py "$R/push-affected.tsv" "$R/gen-push" /var/tmp/kprog-tmp/vfscalar5-push 2 < /dev/null || { rc=$?; echo "generation exit $rc; loading completed requests" >&2; [ "$rc" -eq 1 ] || exit "$rc"; }
mkdir -p "$R/v-push"
REQ="$R/push-affected.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-15 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 2 "$R/gen-push" "$R/v-push" > "$R/v-push.log" 2>&1 < /dev/null
echo checked > "$R/push.stage"
# Keep the lock until the task commits or removes its own hunk.
while [ ! -e "$R/push.release" ]; do sleep 2; done
