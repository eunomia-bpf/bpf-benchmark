#!/usr/bin/env python3
"""Audit retained runs 11/13 offline; launch no workload, guest, checker or image."""
from pathlib import Path
import collections,csv,gzip,hashlib,json,re,statistics
OUT=Path(__file__).resolve().parent
RAW=Path('/workspaces/kprog-raw')
def sha(data):return hashlib.sha256(data).hexdigest()
def file_sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def write(name,rows):
    with (OUT/name).open('w') as f:
        w=csv.DictWriter(f,rows[0].keys(),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
phases=[];workloads=[];cases=[];evidence=[]
metric=re.compile(r'metrc:.*?\]\s+(\w+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)')
for run,input_path in [(11, '/workspaces/kprog-raw/arm64-spark-run11/spark-9773/root/workspaces/repository/corpus/results/arm64_qemu_corpus_19700101_000003_362385/details/apps/bcc__set.json'), (11, '/workspaces/kprog-raw/arm64-spark-run11/spark-9773/root/workspaces/repository/corpus/results/arm64_qemu_corpus_19700101_000006_190526/details/apps/bcc__set.json'), (11, '/workspaces/kprog-raw/arm64-spark-run11/spark-d5fe/root/workspaces/repository/corpus/results/arm64_qemu_corpus_19700101_000002_852093/details/apps/tetragon__observer.json'), (11, '/workspaces/kprog-raw/arm64-spark-run11/spark-d5fe/root/workspaces/repository/corpus/results/arm64_qemu_corpus_19700101_000003_654810/details/apps/tetragon__observer.json'), (13, '/workspaces/kprog-raw/arm64-spark-run13/spark-9773/root/workspaces/repository/corpus/results/arm64_qemu_corpus_19700101_000002_806834/details/apps/bcc__set.json'), (13, '/workspaces/kprog-raw/arm64-spark-run13/spark-d5fe/root/workspaces/repository/corpus/results/arm64_qemu_corpus_19700101_000005_364290/details/apps/tetragon__observer.json')]:
 for path in [Path(input_path)]:
    if path.name not in ('bcc__set.json','tetragon__observer.json'):continue
    data=path.read_bytes();app=json.loads(data);root=path.parents[1];meta_path=root/'result.json';meta_data=meta_path.read_bytes();meta=json.loads(meta_data)
    if app['status']!='ok' or app.get('post_rejit') is None:continue
    stats=meta['bpf_stats'];name=path.stem
    totals={};names={};durations={};group_rates={}
    for phase in ('baseline','post_rejit'):
        bpf=app[phase]['bpf'];names[phase]=collections.Counter((v['name'],v['type']) for v in bpf.values());sample_rates=[];durations[phase]=[];group_rates[phase]=collections.defaultdict(list)
        phases.append(dict(run=run,app=name,stats=stats,phase=phase,status=app['status'],error=app['error'],program_rows=len(bpf),positive_counter_rows=sum(v['run_cnt_delta']>0 for v in bpf.values()) if stats else 'unknown: stats disabled',included_counter_rows=sum(v['run_cnt_delta']>=100 for v in bpf.values()) if stats else 'unknown: stats disabled',raw_counter_calls=sum(v['run_cnt_delta'] for v in bpf.values()),name_type_counts=json.dumps({n+'/'+t:c for (n,t),c in sorted(names[phase].items())},sort_keys=True),app_json=str(path),app_sha256=sha(data),result_json=str(meta_path),result_sha256=sha(meta_data)))
        for sample,w in enumerate(app[phase]['workloads']):
            parsed=[];text=w.get('stdout','')+'\n'+w.get('stderr','')
            for line in text.splitlines():
                m=metric.search(line)
                if not m:continue
                stressor,ops,secs,usr,sys,rate,cpu_rate=m.groups();parsed.append(float(rate));group_rates[phase][stressor].append(float(rate))
                workloads.append(dict(run=run,app=name,stats=stats,phase=phase,sample=sample,stressor=stressor,bogo_ops=int(ops),metric_real_seconds=float(secs),user_seconds=float(usr),system_seconds=float(sys),bogo_ops_per_real_second=float(rate),bogo_ops_per_cpu_second=float(cpu_rate),workload_duration_s=w['duration_s'],returncode=w['returncode'],command_sha256=sha(json.dumps(w['command'],sort_keys=True).encode()),app_sha256=sha(data)))
            if not parsed:raise ValueError('stress-ng metric rows missing: '+str(path))
            sample_rates.append(sum(parsed));durations[phase].append(w['duration_s'])
        totals[phase]=statistics.median(sample_rates)
    if stats:continue
    log=root/'shim-logs'/(name+'.post_rejit.log');log=log if log.exists() else Path(str(log)+'.gz')
    stamp=None;replacements=[];starts=[];ends=[];verdicts=[];loads=[];line_count=0;stream_hash=hashlib.sha256()
    with (gzip.open(log,'rb') if log.suffix=='.gz' else log.open('rb')) as inp:
        for line_count,rawline in enumerate(inp,1):
            stream_hash.update(rawline);line=rawline.decode(errors='replace')
            m=re.match(r'^\[([\d.]+) ',line)
            if m:stamp=float(m[1])
            item=dict(run=run,app=name,line=line_count,guest_stamp=stamp,text=line[:650].strip())
            if 'socket: cmd=measure_start' in line:starts.append(item)
            if 'socket: cmd=measure_finish' in line:ends.append(item)
            if 'native-loader replaced' in line:replacements.append(item)
            if 'BPF_PROG_LOAD type=' in line:loads.append(item)
            if line.startswith('kprog-verdict '):
                v=json.loads(line[len('kprog-verdict '):]);err=v.get('verification_error','')
                verdicts.append(dict(line=line_count,preceding_stamp=stamp,source_prog_id=v['source_prog_id'],native_prog_id=v['native_prog_id'],passed=v['b_stock_passed'],error_head=err.splitlines()[0] if err else '',error_tail=err[-350:]))
    if not starts or not ends:raise ValueError('measurement markers absent: '+str(log))
    lo=min(x['guest_stamp'] for x in starts);hi=max(x['guest_stamp'] for x in ends)
    selected=starts+ends+replacements[:1]+replacements[-1:]+[x for x in replacements if lo<=x['guest_stamp']<=hi]+[x for x in loads if lo<=x['guest_stamp']<=hi]
    seen=set()
    for item in selected:
        if item['line'] in seen:continue
        seen.add(item['line']);evidence.append(dict(**item,log=str(log),log_sha256=file_sha(log)))
    failed=[v for v in verdicts if not v['passed']]
    for v in failed[:1]+failed[-1:]:
        evidence.append(dict(run=run,app=name,line=v['line'],guest_stamp=v['preceding_stamp'],text=json.dumps(v,sort_keys=True),log=str(log),log_sha256=file_sha(log)))
    delta={n+'/'+t:names['post_rejit'][(n,t)]-count for (n,t),count in names['baseline'].items() if names['post_rejit'][(n,t)]!=count}
    cases.append(dict(run=run,app=name,app_json=str(path),app_sha256=sha(data),reported_status=app['status'],baseline_programs=sum(names['baseline'].values()),post_programs=sum(names['post_rejit'].values()),post_minus_baseline_name_counts=json.dumps(delta,sort_keys=True),baseline_median_sum_bogo_rates=totals['baseline'],post_median_sum_bogo_rates=totals['post_rejit'],throughput_ratio=totals['post_rejit']/totals['baseline'],baseline_stressor_medians=json.dumps({k:statistics.median(v) for k,v in group_rates['baseline'].items()},sort_keys=True),post_stressor_medians=json.dumps({k:statistics.median(v) for k,v in group_rates['post_rejit'].items()},sort_keys=True),baseline_durations=json.dumps(durations['baseline']),post_durations=json.dumps(durations['post_rejit']),measure_start_command_first=lo,measure_finish_command_last=hi,replacements_before_command=sum(x['guest_stamp']<lo for x in replacements),replacements_between_commands=sum(lo<=x['guest_stamp']<=hi for x in replacements),replacements_after_finish_command=sum(x['guest_stamp']>hi for x in replacements),last_replacement_guest_stamp=replacements[-1]['guest_stamp'] if replacements else '',stock_pass_count=sum(v['passed'] for v in verdicts),stock_fail_count=len(failed),verdict_error_heads=json.dumps(dict(collections.Counter(v['error_head'] for v in failed)),sort_keys=True),log=str(log),log_stored_sha256=file_sha(log),log_uncompressed_sha256=stream_hash.hexdigest(),log_lines=line_count,scope='retained stats-off throughput/coverage audit; zero counters cannot establish activity; command timestamps are not RPC completion times; no new runtime work'))
write('run13-audit-phases.tsv',phases);write('run13-audit-workloads.tsv',workloads);write('run13-audit-cases.tsv',cases);write('run13-audit-evidence.tsv',evidence)
for r in cases:print(r['run'],r['app'],'throughput',round(r['throughput_ratio'],6),'programs',r['baseline_programs'],r['post_programs'],'replacements',r['replacements_before_command'],r['replacements_between_commands'],r['replacements_after_finish_command'],'verdict pass/fail',r['stock_pass_count'],r['stock_fail_count'])
