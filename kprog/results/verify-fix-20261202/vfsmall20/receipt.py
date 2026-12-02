"""Record each new-B load and its preceding program verdict."""
from pathlib import Path
import csv,gzip,json,os,shutil,subprocess,sys,tarfile
D=Path(__file__).parent / os.environ.get('READSET_CASE','')
V=Path(os.environ.get('READSET_RAW','/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall20/readset'))
phase=sys.argv[1]
if phase=='baseline':
    source=Path('kprog/results/verify-fix-20261202/vfscalar21/programs.tsv')
    rows=list(csv.DictReader(source.open(),delimiter='\t'))
    assert len(rows)==388
    for r in rows:
        r['status']=r['after_status'] if r['after_status']!='pending' else r['before_status']
    if os.environ.get('READSET_CASE')=='indexed':
        completed={r['key']:r for r in json.loads((D.parent/'programs.json').read_text())}
        first=V.parent/'readset'
        commit=(first/'production-commit.txt').read_text().strip()
        for r in rows:
            key=r['run']+'-'+r['post']
            if key in completed:
                r.update(status=completed[key]['status'],after_status=completed[key]['status'],
                    generator_commit=commit,generator_matches=commit,
                    generation=str(first/'gen'/key/'gen.json'),verdict=str(first/'verdicts'/(key+'.json')))
    (V/'baseline.json').write_text(json.dumps(rows,indent=2)+'\n')
    shutil.copyfile(source,V/'baseline-programs.tsv')
    if os.environ.get('READSET_CASE')=='indexed':
        with (V/'baseline-programs.tsv').open('w') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='	');writer.writeheader();writer.writerows(rows)
    requests=Path('/workspaces/kprog-raw/verify-separate-20261201/requests.tsv').read_text().splitlines(True)
    requests=[r for r in requests if r.split('\t')[3]]
    names={'kernel_write_magic_return','vfs_write_magic_return','vfs_writev_magic_return'} if os.environ.get('READSET_CASE')=='indexed' else {'trace_security_socket_accept','cgroup_bpf_run_filter_skb'}
    for name,chosen in [('all',requests),('affected',[r for r in requests if r.split('\t')[3] in names]),('application',[r for r in requests if r.split('\t')[1]=='tracee' and r.split('\t')[3] not in names]),('remaining',[r for r in requests if r.split('\t')[1]!='tracee'])]:
        (V/(name+'.tsv')).write_text(''.join(chosen))
    sys.exit()
base={r['run']+'-'+r['post']:r for r in json.loads((V/'baseline.json').read_text())}
def records(stage):
    out=[]
    for line in (V/(stage+'.tsv')).read_text().splitlines():
        r=line.split('\t');key=r[0]+'-'+r[2];p=V/'verdicts'/(key+'.json')
        gen=json.loads((V/'gen'/key/'gen.json').read_text())
        rec=json.loads(p.read_text()) if p.exists() else dict(status='generation-error',error=gen['error'])
        log=V/'verdicts'/(key+'.log.gz')
        if log.exists() and rec['status']=='refused':
            lines=gzip.open(log,'rt').read().splitlines()
            tail=next((i for i,l in enumerate(lines) if l.startswith('verification time ')),len(lines))
            if tail:rec['error']=lines[tail-1]
        out.append(dict(rec,key=key,app=r[1],entry=r[3],before_status=base[key]['status']))
    return out
if phase in ('affected','application','remaining'):
    out=records(phase)
    (V/(phase+'-verdicts.json')).write_text(json.dumps(out,indent=2)+'\n')
    for r in out:
        if phase=='affected' or r['status']!=r['before_status']:print(r['app'],r['entry'],r['before_status'],r['status'],r.get('error',''))
    assert not [r for r in out if r['before_status']=='accepted' and r['status']!='accepted'],'Prior acceptance lost'
    sys.exit()
stages=[s for s in ('affected','application','remaining') if (V/(s+'-verdicts.json')).exists()]
rows=sum((records(s) for s in stages),[])
(D/'programs.json').write_text(json.dumps(rows,indent=2)+'\n')
checked={r['key']:r for r in rows}
with (D/'counts.tsv').open('w') as f:
    f.write('app\tbefore_accepted\tnew_B_accepted\tnew_B_checked\tapplication_programs\n')
    for app in ('otel','tracee','tetragon','bcc','cilium','katran'):
        keys=[k for k,r in base.items() if r['app']==app]
        f.write('%s\t%d\t%d\t%d\t%d\n'%(app,sum(base[k]['status']=='accepted' for k in keys),sum(checked[k]['status']=='accepted' for k in keys if k in checked),sum(k in checked for k in keys),len(keys)))
for name in ('baseline.json','baseline-programs.tsv','source.txt','verification-tool.txt','applied.patch','before-frames.json','frames.json','hunk-state.txt','production-commit.txt'):
    if (V/name).exists():shutil.copyfile(V/name,D/name)
with tarfile.open(D/'logs.tar.gz','w:gz') as tar:
    for r in rows:
        key=r['key']
        for p in [V/'gen'/key/n for n in ('gen.json','generation.log','cache.json','provenance.json')]+list((V/'verdicts').glob(key+'.*')):
            if p.is_file():tar.add(p,arcname=key+'/'+p.name)
print((D/'counts.tsv').read_text(),end='')
