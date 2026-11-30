#!/usr/bin/env python3
"""Pre-build C2 evidence: disassemble retained bitcode, read existing compiler receipts."""
from pathlib import Path
from elftools.elf.elffile import ELFFile
import collections,csv,hashlib,json,re,subprocess
OUT=Path(__file__).resolve().parent
ROOT=Path('/workspaces/repository')
STAGE=Path('/var/tmp/kprog-tmp/coord-arm-natives/root.run11-20261129/artifacts/user/native-bpf/arm64')
SCRATCH=Path('/var/tmp/kprog-tmp/armperf');SCRATCH.mkdir(exist_ok=True)

def write(name,rows):
    with (OUT/name).open('w') as f:
        w=csv.DictWriter(f,list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
metrics=list(csv.DictReader((OUT/'static-P-metrics.tsv').open(),delimiter='\t'))
cache={};ops=[];functions=[]
for m in metrics:
    key=(m['app'],m['object']);path=STAGE/m['app']/m['object']
    if key not in cache:
        with path.open('rb') as f:
            elf=ELFFile(f);sec=elf.get_section_by_name('.llvmbc')
            if not sec:raise ValueError(('No retained bitcode',path))
            bc=sec.data()
        p=subprocess.run(['llvm-dis-18','-o','-','-'],input=bc,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        if p.returncode:raise ValueError(('Cannot read bitcode',path,p.stderr.decode()))
        text=p.stdout.decode();dest=SCRATCH/(m['app']+'-'+m['object']+'.ll');dest.write_text(text)
        current=None;byfunc=collections.defaultdict(list);attrs={};graph=collections.defaultdict(set)
        for line in text.splitlines():
            mo=re.match(r'define .*?@(?:"([^"]+)"|([^ (]+))\(.*',line)
            if mo:current=mo[1] or mo[2];attrs[current]=line
            if current:
                for target in re.finditer(r'\b(?:call|invoke)\b.*?@(?:"([^"]+)"|([^ (]+))\(',line):graph[current].add(target[1] or target[2])
            if current and ('atomicrmw ' in line or 'cmpxchg ' in line):
                op=re.search(r'atomicrmw\s+(\w+)|\b(cmpxchg)\b',line);operation=op[1] or op[2]
                order=next((x for x in ['seq_cst','acq_rel','acquire','release','monotonic','unordered'] if x in line),'unknown')
                byfunc[current].append((operation,order,line.strip()))
            if line=='}':current=None
        feature=re.search(r'"target-features"="([^"]+)"',text)
        cache[key]=(byfunc,attrs,graph,hashlib.sha256(bc).hexdigest(),hashlib.sha256(text.encode()).hexdigest(),str(dest),feature[1] if feature else 'not recorded')
        for name,values in byfunc.items():
            for op,order,line in values:ops.append(dict(app=m['app'],object=m['object'],function=name,operation=op,ordering=order,IR=line,scope='retained module source site; not dynamic frequency'))
    byfunc,attrs,graph,bcsha,irsha,dest,features=cache[key];v=byfunc.get(m['symbol'],[])
    reachable=set();queue=[m['symbol']]
    while queue:
        name=queue.pop()
        if name in reachable:continue
        reachable.add(name);queue.extend(graph.get(name,set())-reachable)
    atomic_owners=sorted(name for name in reachable if byfunc.get(name))
    reached=[site for name in atomic_owners for site in byfunc[name]]
    functions.append(dict(app=m['app'],object=m['object'],function=m['symbol'],bitcode_sha256=bcsha,IR_sha256=irsha,direct_IR_atomic_sites=len(v),direct_call_closure_IR_atomic_sites=len(reached),closure_atomic_functions=','.join(atomic_owners) or 'none',P_exclusive_load_sites=m['exclusive_load_sites'],operations=','.join(sorted({op+':'+order for op,order,line in reached})) or 'none in direct-call closure',expected_change='candidate LSE add/or/and lowering; preserve ordering/result use' if reached or int(m['exclusive_load_sites']) else 'no direct P exclusive loop; tail targets are separate',embedded_target_features=features,IR_scratch=dest,scope='IR direct-call closure over-approximates live paths; callbacks/tail targets not expanded'))
write('lse-hot-functions.tsv',functions);write('lse-retained-module-atomics.tsv',ops)
p=ROOT/'kprog/results/arm64-common-flags-20261126/atomic-probe.json';j=json.loads(p.read_text())
prior=[]
for probe in j['probes']:
    if not any('+lse' in x for x in probe['command']):continue
    prior.append(dict(receipt=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),recorded_utc=j['recorded_utc'],command=' '.join(probe['command']),returncode=probe['returncode'],LSE_asm='; '.join(l.strip() for l in probe['stdout'].splitlines() if any(x in l for x in ['ldadd','ldset','ldclr'])),scope='prior fixture evidence; no compiler was run in this step'))
write('lse-prior-compiler-evidence.tsv',prior)
files=['kprog/perf/one-image-arm64/spark-rotate.sh','kprog/perf/one-image-arm64/Makefile','vendor/bpf/Makefile','kprog/arm64/trusted_specializer.py','kprog/x86/perf_context_lto.cpp']
sources=[]
for name in files:
    p=ROOT/name;raw=p.read_bytes();lines=raw.decode().splitlines()
    loc=[str(i) for i,l in enumerate(lines,1) if any(x in l for x in ['-cpu host','-cpu cortex-a57','NATIVE_ARCH_CFLAGS :=','mtune=neoverse-n1','AARCH64_HELPER_FLAGS =','for (const auto *Attribute','createTargetMachine'])]
    sources.append(dict(path=name,sha256=hashlib.sha256(raw).hexdigest(),line_anchors=','.join(loc),scope='current source read only; x86 branches must stay unchanged'))
write('lse-policy-source-locators.tsv',sources)
print('retained modules',len(cache),'atomic sites',len(ops))
for r in functions:print(r['app'],r['function'],'IR direct',r['direct_IR_atomic_sites'],'closure',r['direct_call_closure_IR_atomic_sites'],'P exclusive',r['P_exclusive_load_sites'],r['operations'])
