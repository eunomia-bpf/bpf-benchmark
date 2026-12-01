#!/usr/bin/env python3
"""Read copied run13/check4 receipts only; never invoke the runtime or compiler."""
from pathlib import Path
import collections,csv,gzip,hashlib,json,re,statistics
OUT=Path(__file__).resolve().parent
RAW=Path('/workspaces/kprog-raw')
APPS={'otelcol-ebpf-profiler__profiling':'OTel','bcc__set':'BCC','cilium__agent':'Cilium','tetragon__observer':'Tetragon','tracee__monitor':'Tracee','katran':'Katran'}
STAMP=re.compile(r'^\[([\d.]+) pid=(\d+) tid=(\d+)\] (.*)')
LOAD=re.compile(r'BPF_PROG_LOAD type=.*? name=(\S*) insn_cnt=(\d+) hash=(\w+)')
def write(name,rows):
 with (OUT/name).open('w') as f:
  w=csv.DictWriter(f,rows[0].keys(),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def span(values):return ';'.join(f'{x:.6f}' for x in values)
windows=[];programs=[];events=[];summaries=[];seen=set()
inputs=[]
for batch,base in [('run13',RAW/'arm64-spark-run13'),('check4',RAW/'perf/arm64-offstack-20261130/spark-check-20261130')]:
 for app_path in sorted(base.rglob('details/apps/*.json')):
  if batch=='check4' and not any(x.endswith('-check4') for x in app_path.parts):continue
  if app_path.stem not in APPS:continue
  inputs.append((batch,app_path))
for batch,app_path in inputs:
 app=json.loads(app_path.read_bytes());detail=app_path.parents[1];meta=json.loads((detail/'result.json').read_bytes())
 stats='on' if meta.get('bpf_stats') else 'off';name=APPS[app_path.stem]
 host=next(x for x in app_path.parts if re.fullmatch(r'spark-[0-9a-f]{4}(?:-check4)?',x))
 key=f'{batch}/{host}/{name}/{stats}/{detail.parent.name}'
 seen.add((name,stats)) if batch=='run13' else None
 log=detail/'shim-logs'/(app_path.stem+'.post_rejit.log')
 if not log.exists():log=Path(str(log)+'.gz')
 if not log.exists():continue
 pending={};native_ids={};verdicts={};replaced=[];starts=[];finishes=[];loads=[];last=0.;streamhash=hashlib.sha256();log_events=[]
 with (gzip.open(log,'rb') if log.suffix=='.gz' else log.open('rb')) as inp:
  for ln,raw in enumerate(inp,1):
   streamhash.update(raw);line=raw.decode(errors='replace').rstrip();m=STAMP.match(line)
   if line.startswith('kprog-verdict '):
    v=json.loads(line[len('kprog-verdict '):]);verdicts[v['native_prog_id']]=v;continue
   if not m:continue
   t=float(m[1]);who=(int(m[2]),int(m[3]));text=m[4];last=max(last,t)
   start=LOAD.match(text)
   if start:
    pending[who]=dict(start=t,line=ln,name=start[1],insns=int(start[2]),hash=start[3]);loads.append((t,ln,text))
   if 'native-loader jit-info native ' in text:
    ident=re.search(r' id=(\d+)',text)
    if ident:native_ids[who]=int(ident[1])
   if 'native-loader replaced ' in text:
    end=dict(time=t,line=ln,text=text);replaced.append(end);p=pending.get(who);v=verdicts.get(native_ids.get(who),{})
    if p:
     programs.append(dict(window=key,pid=who[0],tid=who[1],program=p['name'],source_hash=p['hash'],insns=p['insns'],load_start_s=p['start'],replacement_s=t,total_native_load_s=t-p['start'],start_line=p['line'],replacement_line=ln,native_prog_id=native_ids.get(who,''),b_stock_passed=v.get('b_stock_passed','unknown'),verification_error_head=v.get('verification_error','').splitlines()[0][:220] if v.get('verification_error') else ''))
    pending.pop(who,None)
   if 'native-loader skipped' in text or 'PROG_LOAD ->' in text:pending.pop(who,None)
   if 'socket: cmd=measure_start' in text:starts.append(t);log_events.append((ln,t,text))
   if 'socket: cmd=measure_finish' in text:finishes.append(t);log_events.append((ln,t,text))
 lo=min(starts) if starts else None;hi=max(finishes) if finishes else None
 late=[x for x in replaced if lo is not None and x['time']>=lo]
 lastrep=max((x['time'] for x in replaced),default=None)
 base=(app.get('baseline') or {}).get('bpf',{});post=(app.get('post_rejit') or {}).get('bpf',{})
 status='no post measurement marker' if lo is None else ('defect: replacements after start request' if late else 'observed replacements complete before start request')
 if lo is not None and pending:status+='; pending load at log end'
 row=dict(window=key,batch=batch,host=host,app=name,stats=stats,app_status=app.get('status'),assessment=status,baseline_program_rows=len(base),post_program_rows=len(post),baseline_positive_rows=sum(x['run_cnt_delta']>0 for x in base.values()) if stats=='on' else 'unobserved',post_positive_rows=sum(x['run_cnt_delta']>0 for x in post.values()) if stats=='on' else 'unobserved',replacement_count=len(replaced),first_load_s=min((x[0] for x in loads),default=''),last_replacement_s=lastrep if lastrep is not None else '',measure_start_request_s=span(starts),measure_finish_request_s=span(finishes),last_replacement_minus_first_start_s=lastrep-lo if lastrep is not None and lo is not None else '',replacements_after_start_request=len(late) if lo is not None else '',replacements_after_finish_request=sum(x['time']>hi for x in replaced) if hi is not None else '',pending_loads_at_end=json.dumps([dict(pid=k[0],tid=k[1],**v) for k,v in pending.items()],sort_keys=True),error=str(app.get('error',''))[:300],app_json=str(app_path),app_sha256=digest(app_path),log=str(log),log_stored_sha256=digest(log),log_uncompressed_sha256=streamhash.hexdigest(),log_end_s=last)
 windows.append(row)
 selected=list(log_events)
 for item in replaced[:1]+replaced[-1:]+late:selected.append((item['line'],item['time'],item['text']))
 if lo is not None:
  selected.extend((n,t,text) for t,n,text in loads if t>=lo)
 for n,t,text in sorted(set(selected)):events.append(dict(window=key,line=n,guest_s=t,text=text[:450]))
 pp=[x for x in programs if x['window']==key];ds=[x['total_native_load_s'] for x in pp]
 summaries.append(dict(window=key,completed_pairs=len(pp),b_pass=sum(x['b_stock_passed'] is True for x in pp),b_fail=sum(x['b_stock_passed'] is False for x in pp),b_generation_fail=sum(x['verification_error_head'].startswith('B generation failed') for x in pp),b_verifier_fail=sum(x['verification_error_head'].startswith('service simulator verification failed') for x in pp),native_load_mean_s=statistics.mean(ds) if ds else '',native_load_min_s=min(ds) if ds else '',native_load_median_s=statistics.median(ds) if ds else '',native_load_p90_s=sorted(ds)[max(0,(9*len(ds)+9)//10-1)] if ds else '',native_load_max_s=max(ds) if ds else '',sum_native_load_s=sum(ds),first_load_to_last_replacement_s=lastrep-min(x[0] for x in loads) if loads and lastrep else '',b_generation_only_s='not separately timestamped; total native-load duration is an upper bound',unfinished_loads=len(pending)))
for app in APPS.values():
 for stats in ('off','on'):
  if (app,stats) not in seen:
   r={k:'' for k in windows[0]};r.update(window=f'run13/pending/{app}/{stats}',batch='run13',app=app,stats=stats,assessment='pending: no copied app JSON',app_status='pending');windows.append(r)
write('run13-load-windows.tsv',windows);write('load-latency-programs.tsv',programs);write('load-latency-apps.tsv',summaries);write('load-window-evidence.tsv',events)
for r in windows:
 if r['batch']=='run13':print(r['app'],r['stats'],r['app_status'],r['assessment'],'replacements',r['replacement_count'],'last',r['last_replacement_s'],'start',r['measure_start_request_s'],'post/base',r['post_program_rows'],r['baseline_program_rows'],flush=True)
print(len(programs),'completed per-thread native-load pairs;',len(summaries),'logs',flush=True)
