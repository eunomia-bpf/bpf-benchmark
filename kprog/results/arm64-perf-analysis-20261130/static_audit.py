#!/usr/bin/env python3
"""Disassemble retained P and read ELF BTF; never link, compile, load or execute P."""
from pathlib import Path
from elftools.elf.elffile import ELFFile
import csv,hashlib,re,struct,subprocess
OUT=Path(__file__).resolve().parent
BASE=Path('/var/tmp/kprog-tmp/coord-arm-natives')
SCRATCH=Path('/var/tmp/kprog-tmp/armperf');SCRATCH.mkdir(exist_ok=True)

def funcs(path):
    with path.open('rb') as f:
        e=ELFFile(f);out={}
        for s in e.get_section_by_name('.symtab').iter_symbols():
            if s['st_info']['type']=='STT_FUNC' and s['st_size'] and isinstance(s['st_shndx'],int):
                sec=e.get_section(s['st_shndx']);at=s['st_value']-sec['sh_addr']
                out[s.name]=(s['st_value'],sec.data()[at:at+s['st_size']])
        return out

def stage(run,app):return BASE/run/'artifacts/user/native-bpf/arm64'/app

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write(name,rows):
    with (OUT/name).open('w') as f:
        w=csv.DictWriter(f,list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
rows=[]
for p in sorted(stage('root.run8-20261126','tetragon').glob('*.o')):
    q=stage('root.run11-20261129','tetragon')/p.name
    old,new=funcs(p),funcs(q)
    for name in old.keys()&new.keys():
        a,x=old[name];b,y=new[name]
        pairs=[]
        for i in range(0,len(x),4):
            u=int.from_bytes(x[i:i+4],'little')
            if u&0x7f000000!=0x11000000 or ((u>>10)&4095)!=96:continue
            candidates=list(range(0,len(y),4))
            candidates=[n for n in candidates if int.from_bytes(y[n:n+4],'little')&0xffc003ff==u&0xffc003ff and ((int.from_bytes(y[n:n+4],'little')>>10)&4095)==2360]
            if not candidates:continue
            assert len(candidates)==1,(p,name,i,candidates)
            n=candidates[0]
            p5=stage('root.run5-20261123','tetragon')/p.name;p9=stage('root.run9-20261129','tetragon')/p.name
            p7=stage('root.run7-20261124','tetragon')/p.name
            x5=funcs(p5)[name][1];x7=funcs(p7)[name][1];x9=funcs(p9)[name][1]
            assert x5[i:i+4]==x7[i:i+4]==x[i:i+4] and x9[n:n+4]==y[n:n+4]
            rows.append(dict(object=p.name,symbol=name,old_symbol_offset=hex(i),new_symbol_offset=hex(n),old_text_offset=hex(a+i),new_text_offset=hex(b+n),run5_word=x5[i:i+4].hex(),run6_7_word=x7[i:i+4].hex(),run8_word=x[i:i+4].hex(),run9_word=x9[n:n+4].hex(),run11_word=y[n:n+4].hex(),run5_sha256=sha(p5),run6_7_sha256=sha(p7),run8_sha256=sha(p),run9_sha256=sha(p9),run11_sha256=sha(q)))
rows.sort(key=lambda r:(r['object'],r['symbol'],r['old_symbol_offset']))
assert len(rows)==42,len(rows)
write('tetragon-thread-pid-offsets.tsv',rows)
selected=[('bcc','syscount.native.o','sys_enter'),('bcc','syscount.native.o','sys_exit'),('bcc','vfsstat.native.o','fentry_vfs_open'),('bcc','runqlat.native.o','handle_switch'),('cilium','bpf_lxc.native.o','cil_from_container'),('katran','balancer.native.o','balancer_ingress'),('otelcol-ebpf-profiler','otelcol-ebpf-profiler.native.o','native_tracer_entry'),('tracee','tracee.native.o','tracepoint__raw_syscalls__sys_exit'),('tracee','tracee.native.o','trace_sys_exit'),('tetragon','bpf_generic_tracepoint_v61.native.o','generic_tracepoint_event'),('tetragon','bpf_generic_kprobe_v61.native.o','generic_kprobe_process_filter')]
metrics=[]
for app,obj,name in selected:
    p=stage('root.run11-20261129',app)/obj
    addr,code=funcs(p)[name]
    cmd=['llvm-objdump','-dr','--no-show-raw-insn','--disassemble-symbols='+name,str(p)]
    dis=subprocess.check_output(cmd,text=True)
    dest=SCRATCH/(app+'-'+name+'.dis');dest.write_text(dis)
    insns=[]
    for l in dis.splitlines():
        m=re.match(r'\s*[0-9a-f]+:\s+([a-z][a-z0-9.]*)\s*(.*)',l)
        if m:insns.append(m.groups())
    def count(pred):return sum(pred(mn,args) for mn,args in insns)
    metrics.append(dict(app=app,object=obj,symbol=name,address=hex(addr),P_bytes=len(code),P_sha256=sha(p),symbol_sha256=hashlib.sha256(code).hexdigest(),instruction_count=len(insns),exclusive_load_sites=count(lambda m,a:m in ['ldxr','ldaxr','ldxrb','ldxrh','ldaxrb','ldaxrh']),exclusive_store_sites=count(lambda m,a:m in ['stxr','stlxr','stxrb','stxrh','stlxrb','stlxrh']),stack_pair_sites=count(lambda m,a:m in ['stp','ldp'] and 'sp' in a),stack_access_sites=count(lambda m,a:m.startswith(('ld','st')) and '[sp' in a),branch_link_sites=count(lambda m,a:m in ['bl','blr']),conditional_select_sites=count(lambda m,a:m.startswith(('csel','csinc','csinv','csneg','cset','cinc','cinv','cneg'))),disassembly=str(dest),disassembly_sha256=sha(dest)))
write('static-P-metrics.tsv',metrics)
# Read the sole canonical ELF's BTF directly, without depending on bpftool availability.
p=Path('/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux')
with p.open('rb') as f:b=ELFFile(f).get_section_by_name('.BTF').data()
_,_,_,hlen,toff,tlen,soff,slen=struct.unpack_from('<HBBIIIII',b)
strings=b[hlen+soff:hlen+soff+slen]
def name(i):return strings[i:strings.index(b'\0',i)].decode()
o=hlen+toff;end=o+tlen;fields=[]
while o<end:
    no,info,sz=struct.unpack_from('<III',b,o);kind=(info>>24)&31;vlen=info&65535;kflag=info>>31;o+=12
    sizes={1:4,2:0,3:12,4:12*vlen,5:12*vlen,6:8*vlen,7:0,8:0,9:0,10:0,11:0,12:0,13:8*vlen,14:4,15:12*vlen,16:0,17:4,18:0,19:12*vlen}
    if kind==4 and name(no)=='task_struct':
        for i in range(vlen):
            n,t,off=struct.unpack_from('<III',b,o+12*i)
            if name(n) in ['thread_pid','cgroups','mm','group_leader','real_parent','parent']:
                fields.append(dict(elf=str(p),BTF_sha256=hashlib.sha256(b).hexdigest(),struct='task_struct',member=name(n),byte_offset=(off&0xffffff if kflag else off)//8,struct_size=sz))
    o+=sizes[kind]
assert next(r['byte_offset'] for r in fields if r['member']=='thread_pid')==2360
write('kernel-BTF-offsets.tsv',fields)
print('42 Tetragon thread_pid sites verified across retained runs5/6-7/8/9/11;',len(metrics),'P functions disassembled; canonical BTF offsets recorded')
for m in metrics:print(m['app'],m['symbol'],m['P_bytes'],'LL/SC',m['exclusive_load_sites'],m['exclusive_store_sites'],'SPpairs',m['stack_pair_sites'])
