#!/usr/bin/env python3
"""Read source and already retained boot/map logs; no target code is executed."""
from pathlib import Path
import collections,csv,hashlib,re,subprocess
OUT=Path(__file__).resolve().parent
ROOT=Path('/workspaces/repository')

def write(name,rows):
    with (OUT/name).open('w') as f:
        w=csv.DictWriter(f,list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
refs=[('efda1c107','kprog/x86/native_lab/native_link/src/main.rs',None,['const A64_MRS_X10_TPIDR_EL1','words.push(A64_MRS_X10_TPIDR_EL1)','relocs: Vec::new(),']),('efda1c107','kprog/libnativeloader/src/native_loader.cpp',None,['if (t == BPF_MAP_TYPE_PERCPU_ARRAY)','if (t == BPF_MAP_TYPE_PERCPU_HASH)','if (t == BPF_MAP_TYPE_LRU_PERCPU_HASH)']),('efda1c107','kprog/x86/micro-prog/inline_array.py',None,['extern void *bpf_this_cpu_ptr','return bpf_this_cpu_ptr(base)']),('83e0fabe355d6cf682ba9ce2bb575f1ee1214a16','arch/arm64/net/bpf_jit_comp.c','vendor/linux-framework',['if (cpus_have_cap(ARM64_HAS_VIRT_HOST_EXTN))','case BPF_NATIVE_RELOC_ARM64_PERCPU:']),('83e0fabe355d6cf682ba9ce2bb575f1ee1214a16','arch/arm64/include/asm/percpu.h','vendor/linux-framework',['"msr tpidr_el2','return read_sysreg(tpidr_el2)','"mrs %0, tpidr_el2'])]
sources=[];excerpts=['# Per-CPU source evidence\n\nRead recorded source only; no link/emission/verifier/guest execution.\n']
for rev,path,repo,anchors in refs:
    raw=subprocess.check_output(['git']+(['-C',repo] if repo else [])+['show',rev+':'+path],cwd=ROOT)
    lines=raw.decode().splitlines();hits=[]
    for anchor in anchors:
        at=[i for i,l in enumerate(lines) if anchor in l]
        if not at:raise ValueError((path,anchor))
        for i in at:
            hits.append(str(i+1))
            excerpts.append(f'\n## {rev}:{path}:{i+1}\n\n```text\n'+'\n'.join(f'{j+1}: {lines[j]}'.rstrip() for j in range(max(i-2,0),min(i+5,len(lines))))+'\n```\n')
    sources.append(dict(revision=rev,path=path,sha256=hashlib.sha256(raw).hexdigest(),anchor_lines=','.join(hits),scope='recorded source; not installed instructions'))
write('percpu-sources.tsv',sources);(OUT/'percpu-source-evidence.md').write_text(''.join(excerpts))
boot=Path('/workspaces/kprog-raw/arm64-spark-run11/spark-9773/logs/kvm-boot-test.log')
raw=boot.read_bytes();evidence=[]
for i,l in enumerate(raw.decode(errors='replace').splitlines(),1):
    if 'All CPU(s) started at EL1' in l or 'LSE atomic instructions' in l:
        evidence.append(dict(path=str(boot),sha256=hashlib.sha256(raw).hexdigest(),line=i,text=l,scope='companion run11 boot probe; not every timed guest or installed code dump'))
if len(evidence)!=2:raise ValueError(('Boot evidence changed',evidence))
write('arm64-boot-feature-evidence.tsv',evidence)
maprows=[];summary=[]
for source in csv.DictReader((OUT/'sources.tsv').open(),delimiter='\t'):
    if not source['source'].startswith('arm64-'):continue
    groups=collections.defaultdict(list);counts=collections.Counter()
    for i,l in enumerate(Path(source['log']).read_text().splitlines(),1):
        m=re.search(r'BPF_MAP_CREATE type=(\d+) key_size=(\d+) value_size=(\d+) max_entries=(\d+) name=(\S*)',l)
        if m and m[1] in ['5','6','10']:
            key=tuple(m.groups());groups[key].append(i);counts[m[1]]+=1
    for (kind,key,val,limit,name),loc in sorted(groups.items()):
        maprows.append(dict(source=source['source'],type=kind,key_size=key,value_size=val,max_entries=limit,kernel_name=name or '<empty>',creates=len(loc),first_log_line=min(loc),last_log_line=max(loc),linker_class='PerCpuHash' if kind=='5' else 'PerCpuArray' if kind=='6' else 'Call to kernel LRU-percpu operation',identity='create receipt group; no hot-program map binding inferred'))
    summary.append(dict(source=source['source'],percpu_hash_creates=counts['5'],percpu_array_creates=counts['6'],lru_percpu_hash_creates=counts['10'],scope='all retained post-load create events; not hot lookup counts'))
write('percpu-map-receipts.tsv',maprows);write('percpu-map-summary.tsv',summary)
print('boot evidence',[(r['line'],r['text']) for r in evidence])
print('map receipt groups',len(maprows))
for r in summary:print(r)
