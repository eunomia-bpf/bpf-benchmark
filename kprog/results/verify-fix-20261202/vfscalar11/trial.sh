#!/bin/bash
set -euo pipefail
cd /workspaces/repository
R=/workspaces/kprog-raw/verify-fix-scalar11-20261202
D=kprog/results/verify-fix-20261202/vfscalar11
touch /workspaces/.agent-state/kprog-lanes/locks/generator.want.vfscalar11
exec 9>/workspaces/.agent-state/kprog-lanes/locks/generator
flock -x 9
rm /workspaces/.agent-state/kprog-lanes/locks/generator.want.vfscalar11
export GEN_LOCK_HELD=1
git diff --exit-code HEAD -- kprog/x86 kprog/stock-path kprog/trusted_service.py kprog/trusted_generation.py
git rev-parse HEAD > "$R/source-commit.txt"
true # The compiler is rebuilt after applying the candidate.
sha256sum runner/build-llvmbpf/native_loader/packet-bounds > "$R/compiler-sha256.txt"
python3 - <<'PY'
from pathlib import Path
import csv,json,collections
r=Path('/workspaces/kprog-raw/verify-fix-scalar11-20261202')
rows=Path('/workspaces/kprog-raw/verify-fix-scalar5-20261202/requests.tsv').read_text().splitlines()
r.joinpath('requests.tsv').write_text('\n'.join(rows)+'\n')
r.joinpath('affected.tsv').write_text('\n'.join(l for l in rows if l.split('\t')[2] in {'post-0s9h2j','post-9QcPeN'})+'\n')
before={x['run']+'-'+x['post']:x for x in csv.DictReader(open('kprog/results/verify-baseline-20261202/verdicts.tsv'),delimiter='\t') if x['entry']}
for f in Path('/workspaces/kprog-raw/verify-fix-scalar3-20261202/vA').glob('*.json'):
    v=json.loads(f.read_text())
    if v['status']=='accepted':before[v['key']]['status']='accepted'
prior=Path('kprog/results/verify-fix-20261202/vfscalar9/typed/verdicts.tsv')
if prior.exists():
    for v in csv.DictReader(open(prior),delimiter='\t'):
        before[v['run']+'-'+v['post']]=v
# Include the preceding writer's completed corpus receipt.
prior=Path('kprog/results/verify-fix-20261202/vfsmall8/verdicts.tsv')
if prior.is_file():
    for v in csv.DictReader(open(prior),delimiter=chr(9)):
        before[v['run']+'-'+v['post']]=v
r.joinpath('before.json').write_text(json.dumps(before,indent=2)+'\n')
PY
changed=0
rollback() {
  rc=$?
  if [ "$changed" = 1 ]; then
    patch --silent -R -p1 < "$R/push.patch"
    taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2 > "$R/rebuild-head.log" 2>&1
    echo removed > "$R/hunk-state.txt"
  fi
  exit "$rc"
}
trap rollback EXIT
python3 kprog/results/verify-fix-20261202/vfscalar10/push-edit.py
changed=1
git diff -- kprog/x86/micro-prog/x86_abi.py kprog/x86/x86_sim_local_bpf.h > "$R/push.patch"
python3 kprog/results/verify-fix-20261202/vfscalar11/sign-edit.py
git diff -- kprog/x86/micro-prog/x86_abi.py kprog/x86/x86_sim_local_bpf.h kprog/x86/packet_bounds_ir.cpp > "$R/push.patch"
taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2 > "$R/build.log" 2>&1
sha256sum runner/build-llvmbpf/native_loader/packet-bounds > "$R/compiler-sha256.txt"
mkdir -p /var/tmp/kprog-tmp/vfscalar11-trial-sign
python3 - <<'IR'
from pathlib import Path
cases=[('negative','slt',0,'lookup'),('nonnegative','sge',0,'lookup'),
       ('minus_one','sle',-1,'lookup'),('above_minus_one','sgt',-1,'lookup'),
       ('swapped','sgt',0,'swapped'),('raw','slt',0,'raw'),
       ('offset','slt',0,'offset'),('other_helper','slt',0,'other'),
       ('unsigned','ult',0,'lookup'),('other_boundary','slt',1,'lookup')]
body=['target triple = "bpfel"']
for name,predicate,boundary,kind in cases:
    lines=[f'define i1 @{name}(ptr %map, ptr %key, i64 %raw, i64 %offset) {{']
    helper=2 if kind=='other' else 1
    lines += [f'%p = call ptr inttoptr (i64 {helper} to ptr)(ptr %map, ptr %key)']
    pointer='%p'
    if kind=='offset':
        lines+=['%derived = getelementptr i8, ptr %p, i64 %offset'];pointer='%derived'
    lines += [f'%bits = ptrtoint ptr {pointer} to i64']
    value='%raw' if kind=='raw' else '%bits'
    operands=f'{boundary}, {value}' if kind=='swapped' else f'{value}, {boundary}'
    lines += [f'%test = icmp {predicate} i64 {operands}', 'ret i1 %test', '}']
    body += lines
Path('/var/tmp/kprog-tmp/vfscalar11-trial-sign/cases.ll').write_text(chr(10).join(body)+chr(10))
IR
runner/build-llvmbpf/native_loader/packet-bounds /var/tmp/kprog-tmp/vfscalar11-trial-sign/cases.ll -o /var/tmp/kprog-tmp/vfscalar11-trial-sign/cases.bc > "$R/sign-cases.log" 2>&1
/usr/lib/llvm-18/bin/llvm-dis /var/tmp/kprog-tmp/vfscalar11-trial-sign/cases.bc -o /var/tmp/kprog-tmp/vfscalar11-trial-sign/cases.after.ll
python3 - <<'IR'
from pathlib import Path
import re
text=Path('/var/tmp/kprog-tmp/vfscalar11-trial-sign/cases.after.ll').read_text()
expected={'negative':'ne','nonnegative':'eq','minus_one':'ne','above_minus_one':'eq','swapped':'ne'}
for name,predicate in expected.items():
    body=re.search(r'define i1 @'+name+r'\(.*?^}',text,re.S|re.M).group()
    assert 'icmp '+predicate+' ptr %p, null' in body,body
for name in ('raw','offset','other_helper','unsigned','other_boundary'):
    body=re.search(r'define i1 @'+name+r'\(.*?^}',text,re.S|re.M).group()
    assert 'icmp ' in body and 'icmp ne ptr' not in body and 'icmp eq ptr' not in body,body
Path('/workspaces/kprog-raw/verify-fix-scalar11-20261202/sign-cases-check.txt').write_text('5 equivalent predicates lowered; 5 nonmatching predicates retained'+chr(10))
IR
taskset -c 8-15 python3 kprog/verify/gen.py "$R/affected.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar11-trial 1 < /dev/null || { rc=$?; echo "generation exit $rc; loading completed requests" >&2; [ "$rc" -eq 1 ] || exit "$rc"; }
mkdir -p "$R/affected-verdicts"
REQ="$R/affected.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-15 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 2 "$R/gen" "$R/affected-verdicts" > "$R/affected-guest.log" 2>&1 < /dev/null
python3 - <<'PY'
from pathlib import Path
import json
r=Path('/workspaces/kprog-raw/verify-fix-scalar11-20261202')
rows=r.joinpath('affected.tsv').read_text().splitlines()
vs=[json.loads((r/'affected-verdicts'/(l.split('\t')[0]+'-'+l.split('\t')[2]+'.json')).read_text()) for l in rows]
r.joinpath('affected-verdicts.json').write_text(json.dumps(vs,indent=2)+'\n')
for v in vs: print(v['key'],v['status'],flush=True)
assert next(v for v in vs if v['key'].endswith('post-9QcPeN'))['status']=='accepted','Lookup sign trial retains actions refusal; remove its hunk'
PY
awk -F '	' '$2=="tetragon"' "$R/requests.tsv" > "$R/application.tsv"
taskset -c 8-15 python3 kprog/verify/gen.py "$R/application.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar11-trial 1 < /dev/null || { rc=$?; echo "generation exit $rc; loading completed requests" >&2; [ "$rc" -eq 1 ] || exit "$rc"; }
mkdir -p "$R/application-verdicts"
cp -al "$R/affected-verdicts/." "$R/application-verdicts/"
REQ="$R/application.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-15 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 3 "$R/gen" "$R/application-verdicts" > "$R/application-guest.log" 2>&1 < /dev/null
python3 - <<'CHECK'
from pathlib import Path
import json
r=Path('/workspaces/kprog-raw/verify-fix-scalar11-20261202');before=json.loads((r/'before.json').read_text())
vs=[json.loads(p.read_text()) for p in (r/'application-verdicts').glob('*.json')]
lost=[v['key'] for v in vs if before[v['key']]['status']=='accepted' and v['status']!='accepted']
(r/'application-lost.json').write_text(json.dumps(lost)+chr(10))
assert len(vs)==117 and not lost,(len(vs),lost)
CHECK
# Generate all distinct inputs, then load all recorded requests separately.
python3 - <<'PY'
from pathlib import Path
import hashlib,json
r=Path('/workspaces/kprog-raw/verify-fix-scalar11-20261202');rows=r.joinpath('requests.tsv').read_text().splitlines()
seen={};aliases={};unique=[]
for l in rows:
    f=l.split('\t');key=f[0]+'-'+f[2]
    sig=(f[3],hashlib.sha256(Path(f[4]).read_bytes()).hexdigest(),hashlib.sha256(Path(f[5]).read_bytes()).hexdigest())
    if sig not in seen: seen[sig]=key;unique.append(l)
    aliases[key]=seen[sig]
r.joinpath('unique.tsv').write_text('\n'.join(unique)+'\n')
r.joinpath('aliases.json').write_text(json.dumps(aliases,indent=2)+'\n')
print('requests',len(rows),'distinct inputs',len(unique),flush=True)
PY
taskset -c 8-15 python3 kprog/verify/gen.py "$R/unique.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar11-trial 1 < /dev/null || { rc=$?; echo "generation exit $rc; loading completed requests" >&2; [ "$rc" -eq 1 ] || exit "$rc"; }
python3 - <<'PY'
from pathlib import Path
import json,os
r=Path('/workspaces/kprog-raw/verify-fix-scalar11-20261202');aliases=json.loads(r.joinpath('aliases.json').read_text())
rows=r.joinpath('requests.tsv').read_text().splitlines()
for l in rows:
    f=l.split('\t');key=f[0]+'-'+f[2];producer=aliases[key]
    if key==producer:continue
    dst=r/'gen'/key;src=r/'gen'/producer
    if dst.exists():continue
    dst.mkdir()
    for name in ('trusted_x86.bpf.o','trusted_x86.proof.o','generation.log','cache.json'):
        if (src/name).is_file():os.link(src/name,dst/name)
    g=json.loads((src/'gen.json').read_text());g.update(run=f[0],app=f[1],post=f[2],entry=f[3]);(dst/'gen.json').write_text(json.dumps(g))
    if (src/'artifacts.json').is_file():
        a=json.loads((src/'artifacts.json').read_text());a['simulator_object']=str(dst/'trusted_x86.bpf.o');a['native_proof_object']=str(dst/'trusted_x86.proof.o');(dst/'artifacts.json').write_text(json.dumps(a))
for i in range(2):r.joinpath(f'part{i}.tsv').write_text('\n'.join(rows[i::2])+'\n')
PY
mkdir -p "$R/v0" "$R/v1" "$R/verdicts"
python3 - <<'SEED'
from pathlib import Path
import os
r=Path('/workspaces/kprog-raw/verify-fix-scalar11-20261202')
for i in range(2):
    for row in (r/f'part{i}.tsv').read_text().splitlines():
        f=row.split('	');key=f[0]+'-'+f[2]
        for suffix in ('.json','.log.gz'):
            src=r/'application-verdicts'/(key+suffix)
            if src.is_file():os.link(src,r/f'v{i}'/src.name)
SEED

REQ="$R/part0.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-11 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 3 "$R/gen" "$R/v0" > "$R/v0.log" 2>&1 < /dev/null &
p0=$!
REQ="$R/part1.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=12-15 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 3 "$R/gen" "$R/v1" > "$R/v1.log" 2>&1 < /dev/null &
p1=$!
rc=0;wait "$p0" || rc=$?;wait "$p1" || rc=$?;[ "$rc" = 0 ]
for v in "$R/v0" "$R/v1";do cp -al "$v/"*.json "$v/"*.log.gz "$R/verdicts/";done
python3 kprog/verify/groups.py "$R" "$R/verdicts" "$R/summary" "$R/gen"
python3 - <<'PY'
from pathlib import Path
import json,csv,collections
r=Path('/workspaces/kprog-raw/verify-fix-scalar11-20261202')
before=json.loads(r.joinpath('before.json').read_text());after={x['run']+'-'+x['post']:x for x in csv.DictReader(open(r/'summary/verdicts.tsv'),delimiter='\t')}
lost=[k for k,v in before.items() if v['status']=='accepted' and after[k]['status']!='accepted']
r.joinpath('lost.json').write_text(json.dumps(lost,indent=2)+'\n')
assert not lost,lost
out=['app\tbefore_accepted\tafter_accepted\trequests']
for app in dict.fromkeys(x['app'] for x in before.values()):
    keys=[k for k,v in before.items() if v['app']==app]
    out.append('\t'.join(map(str,[app,sum(before[k]['status']=='accepted' for k in keys),sum(after[k]['status']=='accepted' for k in keys),len(keys)])))
r.joinpath('counts.tsv').write_text('\n'.join(out)+'\n')
PY
cp "$R/summary/"* "$R/counts.tsv" "$R/source-commit.txt" "$R/compiler-sha256.txt" "$R/push.patch" "$D/"
printf '%s\n\n%s\n' 'x86 B: preserve nullability through map lookup sign tests and PUSH' 'Design: the faithful interpreter is specialized to P to produce B for the stock verifier. PUSH enumerates cells whose native values may carry pointers, saves their full-width facts and POP retrieves them before releasing the source slot. Scalar-only PUSH destinations retain their byte representation. For an unchanged map lookup result, the supported 64-bit Linux kernel address domain is null or negative; the existing sign predicate is expressed as its equivalent null predicate. Derived pointers, scalar values, other helper returns and other bounds retain their comparisons. The per-program tool checked the affected programs and all 388 requests.' > "$R/message-production.txt"
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfscalar11 "$R/message-production.txt" kprog/x86/micro-prog/x86_abi.py kprog/x86/x86_sim_local_bpf.h kprog/x86/packet_bounds_ir.cpp "$D/groups.md" "$D/verdicts.tsv" "$D/counts.tsv" "$D/source-commit.txt" "$D/compiler-sha256.txt" "$D/push.patch"
changed=0
echo committed > "$R/hunk-state.txt"
