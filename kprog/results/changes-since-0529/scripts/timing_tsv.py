import csv,re,subprocess,glob,bisect,os,sys
os.chdir('/workspaces/repository')
rows={}
for r in csv.DictReader(open('/workspaces/.agent-state/kprog-lanes/dashboard/runs.tsv'),delimiter='\t'):
    if r['arch']=='x86' and r['start']>='2026-05-29':
        rows.setdefault(r['run'],{}).update(batch=r.get('batch',''),app=r['app'],stats=r['stats'],start=r['start'],end=r['end'],ebpf_ns=r['ebpf_ns'],native_ns=r['native_ns'],per_call=r['per_call'],throughput=r['throughput'],defect=r.get('defect',''))
for r in csv.DictReader(open('kprog/results/timing-history-20261127/all-runs.tsv'),delimiter='\t'):
    if r['kind']=='x86_kvm' and r['started']>='2026-05-29':
        d=rows.setdefault(r['run'],{}); d.setdefault('app',r['app']); d.setdefault('start',r['started'])
        d['samples']=r['samples'];d['seconds']=r['seconds']
        if not d.get('ebpf_ns'): d.update(stats='on',ebpf_ns=r['ebpf_ns'],native_ns=r['native_ns'],per_call=r['ratio'])
# images from records
img={}
for f in glob.glob('kprog/results/*/*.md')+['COORDINATION.md','kprog/docs/todo.md']:
    try:t=open(f,errors='ignore').read()
    except: continue
    for line in t.splitlines():
        runs=re.findall(r'x86_kvm_corpus_\d{8}_\d{6}_\d{6}',line)
        ims=re.findall(r'(?:image|镜像)[ `:]*([0-9a-f]{12})\b',line)
        if runs and len(set(ims))==1:
            for r in runs: img.setdefault(r,set()).add(ims[0]+'('+os.path.basename(os.path.dirname(f)) +')')
BIMG={'x86-rotate-20261128':'6b88c0ba4c22 (code 417a72442; x86-rotate-20261128/README.md)','x86-rotate-20261129':'4ac11a36f634 (x86-rotate-20261129/README.md)','x86-rotate-20261129-d295':'d29537538491 (source 28feb1363; timing-summary-20261129/README.md)','x86-tetragon-repeat-20261129':'d29537538491 (timing-summary-20261129/README.md)'}
log=subprocess.check_output(['git','log','--format=%ct %h','--first-parent','82ec89cb4..HEAD'],text=True).split('\n')
cs=sorted((int(a.split()[0]),a.split()[1]) for a in log if a)
ts=[c[0] for c in cs]
import datetime
def head(start):
    t=int(datetime.datetime.fromisoformat(start).replace(tzinfo=datetime.timezone.utc).timestamp())
    i=bisect.bisect_right(ts,t)-1
    return cs[i][1] if i>=0 else ''
out=open('kprog/results/changes-since-0529/timing.tsv','w')
cols=['run','start','batch','app','stats','samples','seconds','ebpf_ns_per_call','native_ns_per_call','ebpf_over_native','throughput_native_over_ebpf','image_named_in_records','master_head_at_start']
out.write('\t'.join(cols)+'\n')
for run,d in sorted(rows.items(),key=lambda kv:kv[1]['start']):
    out.write('\t'.join([run,d['start'],d.get('batch',''),d['app'],d.get('stats',''),d.get('samples',''),d.get('seconds',''),d.get('ebpf_ns',''),d.get('native_ns',''),d.get('per_call',''),d.get('throughput',''),(BIMG.get(d.get('batch',''),'') or ';'.join(sorted(img.get(run,[])))),head(d['start'])])+'\n')
print(len(rows))
