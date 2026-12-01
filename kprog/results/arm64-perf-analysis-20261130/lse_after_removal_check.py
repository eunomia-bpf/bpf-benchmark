# Links every global function of the staged arm64 natives in proof mode with the installed native-link and counts LSE read-modify-write words
# in the output .text: fetch forms (Rt != XZR, as clang emitted them) and store forms (Rt == XZR, A = R = 0). After the removal the store forms
# of the output equal those already in P (clang emits none), so the count of rewritten words is 0.
import subprocess,os,sys,collections,tempfile,pathlib
from concurrent.futures import ThreadPoolExecutor
from elftools.elf.elffile import ELFFile
R='/workspaces/repository';S=R+'/vendor/build/native-bpf/arm64/stage'
NEW=R+'/.cache/qemu-arm64-root/usr/local/bin/native-link'
env=dict(os.environ,QEMU_LD_PREFIX=R+'/.cache/qemu-arm64-root')
def rmw(w):return (w&0x3f208c00)==0x38200000 and (w>>30)>=2 and ((w>>12)&7) in (0,1,3)
def count(data,c):
    for j in range(0,len(data),4):
        w=int.from_bytes(data[j:j+4],'little')
        if rmw(w):c['store_form' if (w&31)==31 and not (w>>22)&3 else 'fetch_form']+=1
jobs=[];ptotal=collections.Counter()
for p in sorted(pathlib.Path(S).rglob('*.native.o')):
    app=p.relative_to(S).parts[0]
    with open(p,'rb') as f:
        e=ELFFile(f);st=e.get_section_by_name('.symtab')
        for sy in st.iter_symbols():
            if sy['st_info']['type']=='STT_FUNC' and sy['st_info']['bind']=='STB_GLOBAL' and sy['st_size']>0:jobs.append((app,str(p),sy.name))
        for s in e.iter_sections():
            if s['sh_flags']&4 and s.name.startswith('.text'):count(s.data(),ptotal)
print('entries',len(jobs),'P sections',dict(ptotal))
tmp=tempfile.mkdtemp(dir='/var/tmp/kprog-tmp/armroot')
def one(a):
    i,(app,obj,sym)=a;out=f'{tmp}/{i}.o'
    r=subprocess.run(['qemu-aarch64-static','-L','/usr/aarch64-linux-gnu',NEW,'--input',obj,'--symbol',sym,'--output',out,'--mode','proof'],env=env,capture_output=True,stdin=subprocess.DEVNULL)
    c=collections.Counter()
    if r.returncode:c['link_fail']+=1;return app,c
    with open(out,'rb') as f:
        for s in ELFFile(f).iter_sections():
            if s['sh_flags']&4 and s.name.startswith('.text'):count(s.data(),c)
    os.remove(out);return app,c
res=collections.defaultdict(collections.Counter)
with ThreadPoolExecutor(6) as ex:
    for app,c in ex.map(one,enumerate(jobs)):res[app]['entries']+=1;res[app].update(c)
for a,c in sorted(res.items()):print(a,dict(c))
print('total',dict(sum(res.values(),collections.Counter())))
