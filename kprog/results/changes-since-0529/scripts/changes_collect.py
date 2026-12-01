import subprocess,re,os,collections
os.chdir('/workspaces/repository')
paths=[l.strip() for l in open('/tmp/paths.txt') if l.strip()]
ex=[':(exclude)kprog/x86/results',':(exclude)kprog/x86/micro-prog',':(exclude)*__pycache__*',':(exclude)*/results/*']
out=subprocess.check_output(['git','log','--no-renames','--numstat','--format=\x01%H\x02%h\x02%cI\x02%s\x02%b\x03','82ec89cb4..HEAD','--']+paths+ex,text=True,errors='replace')
APPS=['bcc','cilium','katran','otel','tetragon','tracee']
def cat(f):
    if f.startswith('vendor/bpf/'):
        for a in APPS:
            if f.startswith('vendor/bpf/'+a+'/'): return 'app-source:'+a
        return 'vendor/bpf common (headers/Makefile/manifest)'
    if f.startswith('vendor/'):return 'vendor build'
    if 'native_lab' in f or 'native_link' in f:return 'native_link'
    if f.startswith('kprog/libnativeloader'):return 'loader'
    if re.match(r'kprog/(trusted_|helper_abi|kernel_function_abi)',f):return 'trusted service/manifest'
    if re.search(r'(perf_context_lto|link_embedded_ir)\.cpp$',f):return 'load-time LTO compiler (P)'
    if f.startswith('kprog/x86') or f.startswith('native-sim'):return 'x86 simulator/B-side sources'
    if f.startswith('kprog/perf'):return 'timing entry'
    if f.startswith('kprog/build'):return 'image build'
    if f.startswith(('corpus/','micro/','runner/','Makefile')):return 'framework'
    if f.startswith('bpfopt'):return 'shim'
    return 'other'
rows=[]
for ent in out.split('\x01')[1:]:
    head,_,rest=ent.partition('\x03')
    h,hs,date,subj,body=head.split('\x02',4)
    files=[]
    for l in rest.strip().splitlines():
        p=l.split('\t')
        if len(p)==3: files.append(p)
    if not files: continue
    add=sum(int(a) for a,d,f in files if a!='-');dele=sum(int(d) for a,d,f in files if d!='-')
    cats=collections.Counter(cat(f) for a,d,f in files)
    apps=set()
    for a,d,f in files:
        c=cat(f)
        if c.startswith('app-source:'):apps.add(c.split(':')[1])
        else:
            for x in APPS:
                if re.search(r'(^|[/_.-])'+('otel' if x=='otel' else x)+r'([/_.-]|$)',f):apps.add(x)
    subj_apps=sorted(x for x in APPS if re.search(x,subj,re.I))
    msg=subj+'\n'+body
    states=[]
    for s in re.split(r'(?<=[.;])\s+|\n',msg):
        if re.search(r'byte[- ]identical|bytes? (differ|identical|compared)|native bytes|code \d+ ?(->|→|to) ?\d+|\d+ ?(->|→) ?\d+ ?B\b|identical native|same native',s,re.I):states.append(s.strip()[:300])
    fl=[f for a,d,f in files]
    fshow=';'.join(fl[:6])+(';+%d more'%(len(fl)-6) if len(fl)>6 else '')
    rows.append(dict(commit=hs,full=h,date=date,apps=','.join(sorted(apps)) or 'common',subj_apps=','.join(subj_apps),nfiles=len(fl),files=fshow,add=add,dele=dele,cats='; '.join('%s x%d'%(k,v) for k,v in cats.most_common()),subj=subj,states=' | '.join(states[:2]),allfiles=fl))
import pickle;pickle.dump(rows,open('/tmp/chg.pkl','wb'));print(len(rows))
