#!/usr/bin/env python3
"""Reproduce BCC descriptive rates/activity from four copied run11/run13 JSONs."""
from pathlib import Path
import collections,csv,hashlib,json,re,statistics
D=Path(__file__).resolve().parent
METRIC=re.compile(r'metrc:.*?\]\s+(\w+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)')
rates=[];activity=[];inputs=[];conditions=[]
for run in [11,13]:
 for p in sorted((Path('/workspaces/kprog-raw')/f'arm64-spark-run{run}').rglob('details/apps/bcc__set.json')):
  data=p.read_bytes();a=json.loads(data);m=json.loads((p.parents[1]/'result.json').read_bytes());stats='on' if m['bpf_stats'] else 'off';case=f'run{run}/{stats}'
  inputs.append(dict(case=case,app_json=str(p),sha256=hashlib.sha256(data).hexdigest()))
  for phase in ['baseline','post_rejit']:
   times=[w['duration_s'] for w in a[phase]['workloads']];groups=collections.defaultdict(list)
   for i,w in enumerate(a[phase]['workloads']):
    for line in (w.get('stdout','')+'\n'+w.get('stderr','')).splitlines():
     q=METRIC.search(line)
     if q:
      stressor,ops,real,usr,sys,rate,cpu=q.groups();groups[stressor].append(dict(ops=int(ops),real=float(real),usr=float(usr),sys=float(sys),rate=float(rate),cpu=float(cpu),duration=w['duration_s'],rc=w['returncode']))
     if any(x in line for x in ['system call tests','sched_autogroup','failed:','failed,']):conditions.append(dict(case=case,phase=phase,sample=i,evidence=line[:500]))
   for stressor,ss in groups.items():
    med=lambda k:statistics.median(x[k] for x in ss)
    seq=lambda k:';'.join(str(x[k]) for x in ss)
    rates.append(dict(case=case,phase=phase,stressor=stressor,sample_bogo_ops=seq('ops'),sample_rates=seq('rate'),median_rate=med('rate'),median_cpu_rate=med('cpu'),median_user_s=med('usr'),median_system_s=med('sys'),sample_duration_s=seq('duration'),sample_returncodes=seq('rc'),median_cpu_s=statistics.median(x['usr']+x['sys'] for x in ss),sample_cpu_s=';'.join(str(round(x['usr']+x['sys'],2)) for x in ss)))
   for pid,x in a[phase]['bpf'].items():
    activity.append(dict(case=case,phase=phase,program_id=pid,name=x['name'],type=x['type'],calls=x['run_cnt_delta'] if stats=='on' else 'unobserved:stats-off',time_ns=x['run_time_ns_delta'] if stats=='on' else 'unobserved:stats-off',counted_seconds=sum(times),mean_ns=x['run_time_ns_delta']/x['run_cnt_delta'] if x['run_cnt_delta'] else '',jited_bytes=x.get('bytes_jited','')))
for name,rows in [('bcc-rate-phases.tsv',rates),('bcc-activity.tsv',activity),('bcc-rate-inputs.tsv',inputs),('bcc-guest-conditions.tsv',conditions)]:
 with (D/name).open('w') as f:
  w=csv.DictWriter(f,rows[0].keys(),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
print('BCC receipt tables:',len(inputs),'inputs;',len(rates),'phase/stressor rows;',len(activity),'program/phase rows')
