#!/usr/bin/env python3
"""Offline ledger of the two specified historical references; no process/guest loading."""
import collections,csv,hashlib,json,re
from pathlib import Path
ROOT=Path('/workspaces/repository')
OUT=ROOT/'kprog/results/arm64-perf-analysis-20261130'
raw=Path('/workspaces/kprog-raw/arm64-spark-run11')
selected=[]
for r in csv.DictReader((ROOT/'kprog/results/timing-summary-20261129/runs.tsv').open(),delimiter='\t'):
    if r['stats']!='on': continue
    if r['arch']=='arm64' and r['batch']=='run11':
        run=r['run'].split('/')[-1]
        paths=list(raw.glob('*/root/workspaces/repository/corpus/results/'+run+'/details/apps/*.json'))
    elif r['arch']=='x86' and (r['batch']=='x86-rotate-20261129-d295' and r['app']!='Tetragon' or r['batch']=='x86-tetragon-repeat-20261129' and r['app']=='Tetragon'):
        paths=list((ROOT/'corpus/results'/r['run']/'details/apps').glob('*.json'))
    else: continue
    assert len(paths)==1,(r,paths)
    selected.append((r,paths[0]))
assert len(selected)==12

def write(name,fields,rows):
    with (OUT/name).open('w') as f:
        w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)

def ns(t,n):return round(t/n,6) if n else ''
def installed(log):
    stamp=re.compile(r'^\[.*? pid=(\d+) tid=(\d+)\] native-loader jit-info (original|native) fd=(\d+) id=(\d+) type=(\d+) name=(\S*) tag=(\S+) jited_len=(\d+) xlated_len=(\d+)')
    pending={};out={}
    for line,text in enumerate(log.read_text().splitlines(),1):
        m=stamp.match(text)
        if not m:continue
        pid,tid,kind,fd,ident,typ,name,tag,jit,xlated=m.groups();key=(pid,tid)
        value=dict(id=int(ident),tag=tag,jit=int(jit),xlated=int(xlated),line=line)
        if kind=='original':pending[key]=value
        else:
            assert int(ident) not in out,(log,ident)
            out[int(ident)]=pending.pop(key)
    return out

ledgers=[];sources=[];summaries=[];groups=collections.defaultdict(dict)
for r,path in selected:
    j=json.loads(path.read_text());sid=r['arch']+'-'+r['app']
    log=path.parents[1]/'shim-logs'/(path.stem+'.post_rejit.log')
    installs=installed(log)
    sources.append(dict(source=sid,run=r['run'],path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),batch=r['batch'],log=str(log),log_sha256=hashlib.sha256(log.read_bytes()).hexdigest()))
    totals={}
    for phase in ['baseline','post_rejit']:
        counters=sorted(j[phase]['bpf'].values(),key=lambda x:int(x['id']))
        totalcnt=sum(v['run_cnt_delta'] for v in counters if v['run_cnt_delta']>=100)
        totalt=sum(v['run_time_ns_delta'] for v in counters if v['run_cnt_delta']>=100)
        totals[phase]=(totalt,totalcnt)
        expected=float(r['ebpf_ns' if phase=='baseline' else 'native_ns'])
        assert abs(totalt/totalcnt-expected)<0.051,(r,totalt/totalcnt)
        byname=collections.defaultdict(list)
        for v in counters:byname[(v['name'],v['type'])].append(v)
        for (name,typ),values in byname.items():
            eligible=[v for v in values if v['run_cnt_delta']>=100]
            cnt=sum(v['run_cnt_delta'] for v in eligible);t=sum(v['run_time_ns_delta'] for v in eligible)
            groups[(r['app'],name,typ)][(r['arch'],phase)]=(len(values),len(eligible),cnt,t)
            for ordinal,v in enumerate(values,1):
                n=v['run_cnt_delta'];t=v['run_time_ns_delta']
                orig=installs.get(v['id'],{}) if phase=='post_rejit' else {}
                ledgers.append(dict(source=sid,phase=phase,id=v['id'],program=name,type=typ,name_ordinal=ordinal,name_multiplicity=len(values),run_cnt=n,run_time_ns=t,ns=ns(t,n),included=int(n>=100),phase_time_pct=round(100*t/totalt,6) if n>=100 else '',phase_call_pct=round(100*n/totalcnt,6) if n>=100 else '',installed_bytes=v['bytes_jited'],xlated_bytes=v['bytes_xlated'],original_tag=orig.get('tag',''),original_xlated=orig.get('xlated',''),original_jit=orig.get('jit',''),original_info_log_line=orig.get('line','')))
    et,en=totals['baseline'];nt,nn=totals['post_rejit']
    summaries.append(dict(arch=r['arch'],app=r['app'],ebpf_ns=ns(et,en),native_ns=ns(nt,nn),ratio=round((et/en)/(nt/nn),6),ebpf_calls=en,native_calls=nn))
group_rows=[]
for (app,name,typ),records in sorted(groups.items()):
    row=dict(app=app,program=name,type=typ)
    for arch in ['arm64','x86']:
        for phase,label in [('baseline','ebpf'),('post_rejit','native')]:
            prefix=arch+'_'+label
            x=records.get((arch,phase))
            for suffix,value in zip(['instances','included','calls','time_ns','ns'],[*x,ns(x[3],x[2])] if x else ['']*5):row[prefix+'_'+suffix]=value
        a=records.get((arch,'baseline'));b=records.get((arch,'post_rejit'))
        row[arch+'_ratio']=round((a[3]/a[2])/(b[3]/b[2]),6) if a and b and a[2] and b[2] and b[3] else ''
        row[arch+'_identity']='unique name/type' if a and b and a[0]==b[0]==1 else 'group only; instances not paired'
    group_rows.append(row)
write('sources.tsv',['source','run','path','sha256','batch','log','log_sha256'],sources)
write('program-counters.tsv',[k for k in ledgers[0] if k!='xlated_bytes']+['xlated_bytes'],ledgers)
write('program-groups.tsv',list(group_rows[0]),group_rows)
write('app-totals.tsv',list(summaries[0]),summaries)
print('counter rows',len(ledgers),'name/type groups',len(group_rows))
for x in summaries:print(x)

ranked=[]
for row in group_rows:
    arch='arm64';a=row['arm64_ebpf_calls'];b=row['arm64_native_calls']
    if not a or not b:continue
    a,b=int(a),int(b)
    if not a or not b:continue
    app=row['app'];total=next(x for x in summaries if x['arch']=='arm64' and x['app']==app)
    et,nt=float(row['arm64_ebpf_ns']),float(row['arm64_native_ns'])
    w=b/total['native_calls'];we=a/total['ebpf_calls']
    ranked.append(dict(app=app,program=row['program'],type=row['type'],identity=row['arm64_identity'],ebpf_calls=a,native_calls=b,ebpf_ns=et,native_ns=nt,ratio=row['arm64_ratio'],x86_ratio=row['x86_ratio'],native_call_pct=round(100*w,6),within_program_extra_ns=round(w*(nt-et),6),mix_extra_ns=round((w-we)*et,6)))
ranked.sort(key=lambda r:(r['app'],-r['within_program_extra_ns']))
write('ranked-programs.tsv',list(ranked[0]),ranked)
for app in sorted({r['app'] for r in ranked}):
    rows=[r for r in ranked if r['app']==app]
    print('ranked',app,[(r['program'],r['within_program_extra_ns']) for r in rows[:4]])
