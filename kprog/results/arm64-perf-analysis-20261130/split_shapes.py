#!/usr/bin/env python3
"""Offline refinement of retained counters; shape matches are not semantic-tag equality."""
from pathlib import Path
from fractions import Fraction
import collections,csv,hashlib
from elftools.elf.elffile import ELFFile
OUT=Path(__file__).resolve().parent
rows=list(csv.DictReader((OUT/'program-counters.tsv').open(),delimiter='\t'))
selected={'BCC':{'tracepoint__sys','kprobe__cap_cap','sys_enter','sys_exit','sched_switch','sched_wakeup','fentry_vfs_open'},'Tracee':{'tracepoint__raw','trace_sys_enter','trace_sys_exit'}}
groups=collections.defaultdict(list)
for r in rows:
    arch,app=r['source'].split('-',1)
    if r['program'] not in selected.get(app,set()):continue
    size=int(r['original_xlated'] if r['phase']=='post_rejit' else r['xlated_bytes'])
    groups[(arch,app,r['program'],r['type'],size)].append(r)

def fmt(x):return f'{float(x):.6f}' if x is not None else ''
def write(name,data):
    with (OUT/name).open('w') as f:
        w=csv.DictWriter(f,list(data[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(data)

def phase(rs,ph):
    allr=[r for r in rs if r['phase']==ph];kept=[r for r in allr if r['included']=='1']
    calls=sum(int(r['run_cnt']) for r in kept);ns=sum(int(r['run_time_ns']) for r in kept)
    return allr,calls,ns,Fraction(ns,calls) if calls else None
shapes=[];lookup={}
for key,rs in sorted(groups.items()):
    arch,app,name,typ,size=key;d=dict(arch=arch,app=app,program=name,type=typ,original_xlated=size)
    for ph,label in [('baseline','ebpf'),('post_rejit','native')]:
        rr,n,t,avg=phase(rs,ph)
        d.update({label+'_ids':','.join(r['id'] for r in rr),label+'_calls':n,label+'_time_ns':t,label+'_ns':fmt(avg)})
    _,_,_,e=phase(rs,'baseline');_,_,_,n=phase(rs,'post_rejit')
    d['ratio']=fmt(e/n if e is not None and n else None)
    native=[r for r in rs if r['phase']=='post_rejit']
    d['original_tags']=','.join(sorted({r['original_tag'] for r in native}))
    d['original_info_log_lines']=','.join(r['original_info_log_line'] for r in native)
    d['identity']='name/type/original-length shape; baseline tag unavailable'
    shapes.append(d);lookup[key]=rs
write('focused-shapes.tsv',shapes)
# Separate Tracee's raw groups by bytecode shape, not by load order or matched IDs.
# ARM semantic tags were independently resolved earlier; x86 roles remain shape-based.
parts=[('raw_smaller_shape','tracepoint__raw',{'arm64':248,'x86':264}),('raw_larger_shape','tracepoint__raw',{'arm64':304,'x86':320}),('trace_sys_enter','trace_sys_enter',None),('trace_sys_exit','trace_sys_exit',None)]
totals={}
for arch in ['arm64','x86']:
    rr=[r for r in rows if r['source']==arch+'-Tracee' and r['phase']=='post_rejit' and r['included']=='1']
    totals[arch]=(sum(int(r['run_cnt']) for r in rr),sum(int(r['run_time_ns']) for r in rr))
contrib=[];used={a:set() for a in totals}
for label,name,sizes in parts:
    d=dict(part=label)
    for arch,(totalcnt,totalt) in totals.items():
        rr=[r for key,rs in lookup.items() if key[0]==arch and key[1]=='Tracee' and key[2]==name and (sizes is None or key[4]==sizes[arch]) for r in rs if r['phase']=='post_rejit' and r['included']=='1']
        used[arch].update(r['id'] for r in rr)
        n=sum(int(r['run_cnt']) for r in rr);t=sum(int(r['run_time_ns']) for r in rr)
        d[arch+'_ids']=','.join(r['id'] for r in rr);d[arch+'_calls']=n;d[arch+'_time_ns']=t
        d[arch+'_program_ns']=fmt(Fraction(t,n) if n else None);d[arch+'_call_pct']=fmt(Fraction(100*n,totalcnt));d[arch+'_app_contribution_ns']=fmt(Fraction(t,totalcnt))
    delta=Fraction(d['arm64_time_ns'],totals['arm64'][0])-Fraction(d['x86_time_ns'],totals['x86'][0])
    d['native_app_difference_ns']=fmt(delta);d['identity']='cross-ISA source names' if sizes is None else 'cross-ISA relative shape; ARM tags resolved, x86 role inferred'
    contrib.append(d)
d=dict(part='other_counted_programs')
for arch,(n,t) in totals.items():
    rr=[r for r in rows if r['source']==arch+'-Tracee' and r['phase']=='post_rejit' and r['included']=='1' and r['id'] not in used[arch]]
    cnt=sum(int(r['run_cnt']) for r in rr);tm=sum(int(r['run_time_ns']) for r in rr)
    d[arch+'_ids']=','.join(r['id'] for r in rr);d[arch+'_calls']=cnt;d[arch+'_time_ns']=tm;d[arch+'_program_ns']=fmt(Fraction(tm,cnt));d[arch+'_call_pct']=fmt(Fraction(100*cnt,n));d[arch+'_app_contribution_ns']=fmt(Fraction(tm,n))
d['native_app_difference_ns']=fmt(Fraction(d['arm64_time_ns'],totals['arm64'][0])-Fraction(d['x86_time_ns'],totals['x86'][0]));d['identity']='all remaining counted records';contrib.append(d)
for arch,(n,t) in totals.items():
    assert sum(int(r[arch+'_calls']) for r in contrib)==n
    assert sum(int(r[arch+'_time_ns']) for r in contrib)==t
write('tracee-native-contributions.tsv',contrib)
# Preserve a negative provenance result: current x86 ELF is not the timed original.
provenance=[]
for arch in ['arm64','x86']:
    p=Path('/workspaces/repository/vendor/build/.tracee-build')/arch/'dist/tracee.bpf.o'
    with p.open('rb') as f:
        elf=ELFFile(f);syms=elf.get_section_by_name('.symtab')
        for symbol in syms.iter_symbols():
            if symbol.name not in ['tracepoint__raw_syscalls__sys_enter','tracepoint__raw_syscalls__sys_exit']:continue
            index=symbol['st_shndx'];sec=elf.get_section(index);start=symbol['st_value'];size=symbol['st_size'];raw=bytearray(sec.data()[start:start+size])
            for relsec in elf.iter_sections():
                if relsec['sh_type']!='SHT_REL' or relsec['sh_info']!=index:continue
                for rel in relsec.iter_relocations():
                    offset=rel['r_offset']-start
                    if not 0<=offset<size:continue
                    if rel['r_info_type']!=1 or raw[offset]!=0x18:raise ValueError((p,symbol.name,offset))
                    raw[offset+1]=(raw[offset+1]&15)|16;raw[offset+4:offset+8]=bytes(4);raw[offset+12:offset+16]=bytes(4)
            tag=hashlib.sha256(raw).hexdigest()[:16]
            timed=[r for r in rows if r['source']==arch+'-Tracee' and r['phase']=='post_rejit' and r['original_tag']==tag]
            provenance.append(dict(arch=arch,path=str(p),object_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),symbol=symbol.name,ELF_symbol_bytes=size,normalized_tag=tag,timed_native_ids=','.join(r['id'] for r in timed),match='exact semantic tag' if timed else 'NO MATCH; not substituted for timed input'))
write('tracee-current-ELF-provenance.tsv',provenance)
print('focused shape rows',len(shapes))
for r in contrib:print(r['part'],r['arm64_app_contribution_ns'],r['x86_app_contribution_ns'],r['native_app_difference_ns'])
for r in provenance:print(r['arch'],r['symbol'],r['normalized_tag'],r['match'])
