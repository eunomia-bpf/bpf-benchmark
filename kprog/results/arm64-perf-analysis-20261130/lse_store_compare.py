# Differential proof-mode link of every global function in the staged arm64 natives: old native-link (root fd73c3c4...) versus new.
import json,glob,subprocess,os,sys,collections,hashlib,tempfile
from concurrent.futures import ThreadPoolExecutor
from elftools.elf.elffile import ELFFile
R='/workspaces/repository';S=R+'/vendor/build/native-bpf/arm64/stage'
OLD='/var/tmp/kprog-tmp/armroot/native-link.old';NEW='/var/tmp/kprog-tmp/armroot/cargo-arm/aarch64-unknown-linux-gnu/release/native-link'
env=dict(os.environ,QEMU_LD_PREFIX=R+'/.cache/qemu-arm64-root')
jobs=[]
import pathlib
for p in sorted(pathlib.Path(S).rglob('*.native.o')):
    app=p.relative_to(S).parts[0]
    with open(p,'rb') as f:
        e=ELFFile(f);st=e.get_section_by_name('.symtab')
        for sy in st.iter_symbols():
            if sy['st_info']['type']=='STT_FUNC' and sy['st_info']['bind']=='STB_GLOBAL' and sy['st_size']>0:jobs.append((app,str(p),sy.name))
print(len(jobs),file=sys.stderr)
tmp=tempfile.mkdtemp(dir='/var/tmp/kprog-tmp/armroot')
def link(b,obj,sym,tag,i):
    out=f'{tmp}/{tag}{i}.o'
    r=subprocess.run(['qemu-aarch64-static','-L','/usr/aarch64-linux-gnu',b,'--input',obj,'--symbol',sym,'--output',out,'--mode','proof'],env=env,capture_output=True,stdin=subprocess.DEVNULL)
    if r.returncode:return None
    with open(out,'rb') as f:
        e=ELFFile(f);d={s.name:s.data() for s in e.iter_sections() if s['sh_flags']&4 or s.name.startswith('.rela')}
    os.remove(out);return d
def one(a):
    i,(app,obj,sym)=a
    o=link(OLD,obj,sym,'o',i);n=link(NEW,obj,sym,'n',i)
    return app,obj,sym,o,n
res=collections.defaultdict(collections.Counter);bad=[];kinds=collections.Counter()
with ThreadPoolExecutor(6) as ex:
    for app,obj,sym,o,n in ex.map(one,enumerate(jobs)):
        res[app]['entries']+=1
        if o is None or n is None:res[app]['link_fail_old' if o is None else 'link_fail_new']+=1;continue
        if o.keys()!=n.keys():bad.append((obj,sym,'sections'));continue
        for k in o:
            if o[k]==n[k]:continue
            if len(o[k])!=len(n[k]):bad.append((obj,sym,'len '+k));continue
            for j in range(0,len(o[k]),4):
                a=int.from_bytes(o[k][j:j+4],'little');b=int.from_bytes(n[k][j:j+4],'little')
                if a==b:continue
                ok=(k.startswith('.text') and (a&0x3f208c00)==0x38200000 and b==((a&~(3<<22))|31))
                if ok:res[app]['rewritten']+=1;kinds[('ld'+'add clr eor set'.split()[(a>>12)&7 if (a>>12)&7<4 else 0])]+=1
                else:bad.append((obj,sym,k,hex(a),hex(b)))
        if o!=n:res[app]['entries_changed']+=1
for a,c in sorted(res.items()):print(a,dict(c))
print('other differences',len(bad),bad[:5]);print(dict(kinds))
