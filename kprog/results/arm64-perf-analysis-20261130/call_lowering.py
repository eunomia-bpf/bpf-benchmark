#!/usr/bin/env python3
"""Read retained ELF call relocations and recorded source; no rewriting or execution."""
import collections,csv,hashlib,subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile
OUT=Path(__file__).resolve().parent
ROOT=Path('/workspaces/repository')
STAGE=Path('/var/tmp/kprog-tmp/coord-arm-natives/root.run11-20261129/artifacts/user/native-bpf/arm64')

def write(name,rows):
    with (OUT/name).open('w') as f:
        w=csv.DictWriter(f,list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)

def category(symbol):
    if isinstance(symbol['st_shndx'],int):return 'local-call relocation; ordinary BL'
    n=symbol.name
    if n in ['bpf_get_current_task','bpf_get_current_task_btf']:return 'current-task inline'
    if n=='bpf_tail_call':return 'tail-call inline'
    if n=='bpf_get_smp_processor_id':return 'CPU inline if layout fact supplied'
    if n=='bpf_map_lookup_elem':return 'lookup plan dependent: inline or fixed/generic callee'
    return 'ordinary external before further LTO: materialize + BLR'
rows=[];summary=[]
for m in csv.DictReader((OUT/'static-P-metrics.tsv').open(),delimiter='\t'):
    p=STAGE/m['app']/m['object'];raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=m['P_sha256']:raise ValueError(('Input changed',p))
    counts=collections.Counter()
    with p.open('rb') as f:
        elf=ELFFile(f);syms=elf.get_section_by_name('.symtab')
        s=next(x for x in syms.iter_symbols() if x.name==m['symbol']);index=s['st_shndx'];start=s['st_value'];end=start+s['st_size']
        sec=elf.get_section(index);data=sec.data()
        for relsec in elf.iter_sections():
            if relsec['sh_type']!='SHT_RELA' or relsec['sh_info']!=index:continue
            for r in relsec.iter_relocations():
                off=r['r_offset']
                if r['r_info_type']!=283 or not start<=off<end:continue
                target=syms.get_symbol(r['r_info_sym']);kind=category(target);counts[kind]+=1
                at=off-sec['sh_addr'];word=data[at:at+4].hex()
                rows.append(dict(app=m['app'],object=m['object'],caller=m['symbol'],entry_offset=hex(off-start),section_offset=hex(off),word=word,target=target.name or '<section>',addend=r['r_addend'],classification=kind))
    summary.append(dict(app=m['app'],object=m['object'],caller=m['symbol'],P_sha256=m['P_sha256'],call26_sites=sum(counts.values()),ordinary_external=counts['ordinary external before further LTO: materialize + BLR'],lookup_plan_dependent=counts['lookup plan dependent: inline or fixed/generic callee'],current_task_inline=counts['current-task inline'],tail_inline=counts['tail-call inline'],CPU_fact_dependent=counts['CPU inline if layout fact supplied'],local_calls=counts['local-call relocation; ordinary BL'],scope='pre-load P relocations; not installed or executed call counts'))
write('helper-call-sites.tsv',rows);write('helper-call-summary.tsv',summary)
sources=[]
ref='efda1c107';kernel='83e0fabe355d6cf682ba9ce2bb575f1ee1214a16'
specs=[(ref,'kprog/x86/native_lab/native_link/src/main.rs','arm64_helper_call_sequence; rewrite_arm64 result relocs:Vec::new()'),(ref,'kprog/x86/native_lab/native_link/src/x86.rs','HelperCallRel32; target-address sideband relocation'),(ref,'kprog/libnativeloader/src/native_loader.cpp','invoke_native_link requests --output-relocs and retains the result'),(kernel,'arch/arm64/net/bpf_jit_comp.c','should_emit_indirect_call/emit_call; BPF_NATIVE_RELOC_ARM64_CALL')]
for rev,path,role in specs:
    cmd=['git']+(['-C','vendor/linux-framework'] if rev==kernel else [])+['show',rev+':'+path]
    raw=subprocess.check_output(cmd,cwd=ROOT);text=raw.decode();lines=text.splitlines()
    anchors=['fn arm64_helper_call_sequence','relocs: Vec::new(),'] if path.endswith('main.rs') else ['HelperCallRel32 { target_addr: u64 }'] if path.endswith('x86.rs') else ['LinkerOutput invoke_native_link','argv.push_back("--output-relocs")'] if path.endswith('native_loader.cpp') else ['static bool should_emit_indirect_call','static void emit_call','case BPF_NATIVE_RELOC_ARM64_CALL:']
    loc=[]
    for anchor in anchors:
        matches=[str(i) for i,l in enumerate(lines,1) if anchor in l]
        if not matches:raise ValueError((path,anchor))
        loc.append(anchor+':'+','.join(matches))
    sources.append(dict(revision=rev,path=path,source_sha256=hashlib.sha256(raw).hexdigest(),line_anchors='; '.join(loc),role=role))
write('call-lowering-sources.tsv',sources)
print(len(rows),'CALL26 relocations in',len(summary),'selected retained functions')
for r in summary:print(r['app'],r['caller'],'ordinary',r['ordinary_external'],'lookup',r['lookup_plan_dependent'],'task',r['current_task_inline'],'tail',r['tail_inline'],'CPU',r['CPU_fact_dependent'],'local',r['local_calls'])
