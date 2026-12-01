"""Snapshot existing frozen-check logs and classify by the last verifier line."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import gzip,hashlib,io,json,re,tarfile
ROOT=Path('/workspaces/repository');OUT=ROOT/'kprog/results/x86-verify-20261201';RAW=Path('/var/tmp/kprog-tmp/x86verify/check');launch=json.loads((OUT/'check-launch.json').read_text());stamp=datetime.fromisoformat(launch['launched']).strftime('%Y%m%d_%H%M%S');order=[('otel','otelcol-ebpf-profiler','profiling'),('bcc','bcc','set'),('cilium','cilium','agent'),('tetragon','tetragon','observer'),('tracee','tracee','monitor'),('katran','katran','')]
snapshots={};programs=[];apps={}
def capture(p):
 p=Path(p)
 if p.is_file():
  b=p.read_bytes();snapshots[str(p)]=b;return b
 return b''
def lastline(v):
 lines=[l.strip() for l in v.get('verification_error','').splitlines() if l.strip() and not re.match(r'^(verification time |stack depth |processed \d+ insns)',l.strip())]
 return lines[-1] if lines else 'missing verification error'
def klass(v):
 if v.get('b_stock_passed'):return 'accepted'
 if 'Looks like the BPF stack limit is exceeded' in v.get('verification_error',''):return 'B generation: compiler stack limit'
 line=lastline(v)
 patterns=[(r"invalid mem access 'scalar'",'scalar provenance'),(r'invalid (?:read|write|indirect).*stack|stack (?:pointer|access)','stack access'),(r'offset is outside of the packet|invalid access to packet','packet bounds'),(r'dereference of modified ctx ptr','modified context pointer'),(r'only read is supported','readonly write'),(r'unbounded.*(?:memory|access)|unbounded min value','unbounded memory/arithmetic'),(r'jumps is too complex|program is too large|too many (?:states|instructions)','verifier complexity'),(r'infinite loop','infinite loop'),(r'invalid func unknown','unknown helper')]
 for pattern,label in patterns:
  if re.search(pattern,line):return label
 return line
runs=sorted(p for p in (ROOT/'corpus/results').glob('x86_kvm_corpus_*') if p.name[len('x86_kvm_corpus_'):len('x86_kvm_corpus_')+15]>=stamp)
checktext=capture(RAW/'logs/check.log').decode(errors='replace')
for alias,app,mode in order:
 entries=sorted((RAW/'logs').glob('*check-'+app+('_'+mode if mode else '')+'.log'));rows=[];app_runs=[];result_present=False;parse_errors=[]
 for entry in entries:capture(entry)
 for run in runs:
  shims=sorted((run/'details/shim-logs').glob(app+'*post_rejit.log'))
  if not shims:continue
  app_runs.append(str(run));result_present|=(run/'details/result.json').exists()
  for p in [run/'details/progress.json',run/'details/result.json',run/'summary.json']:capture(p)
  for shim in shims:
   text=capture(shim).decode(errors='replace');starts=list(re.finditer('kprog-verdict ',text))
   for i,m in enumerate(starts):
    fragment=text[m.end():starts[i+1].start() if i+1<len(starts) else len(text)];method='raw JSON prefix'
    try:v=json.JSONDecoder().raw_decode(fragment)[0]
    except json.JSONDecodeError:
     fragment=re.sub(r'\[[0-9.]+ pid=\d+ tid=\d+\][^\n]*(?:\n|$)','',fragment).replace('\n','')
     try:v=json.JSONDecoder().raw_decode(fragment)[0];method='removed interleaved shim records and physical newlines'
     except json.JSONDecodeError as e:parse_errors.append(dict(path=str(shim),offset=m.start(),error=str(e)));continue
    names=set(re.findall(r'native-loader jit-info original fd=\d+ id='+str(v['source_prog_id'])+r' type=(\d+) name=(\S+) tag=(\S+)',text));typ,name,tag=next(iter(names)) if len(names)==1 else ('','','')
    v.update(app=alias,name=name,prog_type=typ,original_bpf_tag=tag,shim=str(shim),log_offset=m.start(),parse_method=method,last_verifier_line=lastline(v) if not v.get('b_stock_passed') else '',failure_class=klass(v));rows.append(v)
 failures=Counter(v['failure_class'] for v in rows if not v.get('b_stock_passed'));lines=Counter(v['last_verifier_line'] for v in rows if not v.get('b_stock_passed'));finished=re.findall(r'check '+re.escape(app+('/'+mode if mode else ''))+r' rc=(\d+) run=([^\n]*)',checktext)
 apps[alias]=dict(passed=sum(bool(v.get('b_stock_passed')) for v in rows),total=len(rows),state='completed' if finished else 'running' if entries else 'not started',entry_exit_codes=[int(x[0]) for x in finished],result_present=result_present,runs=app_runs,top_failure_classes=dict(failures.most_common()),last_verifier_line_counts=dict(lines.most_common()),parse_errors=parse_errors);programs+=rows
pending_generations=[]
seen={v.get('evidence','') for v in programs}
for run in runs:
 for request in sorted((run/'details/shim-logs/kprog-verdicts').glob('post-*')):
  if not request.is_dir():continue
  for name in ['metadata.json','generation.log','verification.stderr','generated/commands.jsonl','generated/artifacts.json','generated/trusted_x86.bpf.packed.lowering.json']:capture(request/name)
  if str(request) not in seen:
   files=[p for p in request.rglob('*') if p.is_file()]
   recent=sorted(files,key=lambda p:p.stat().st_mtime)[-5:]
   pending_generations.append(dict(evidence=str(request),metadata=json.loads((request/'metadata.json').read_text()) if (request/'metadata.json').exists() else None,recent_files=[dict(path=str(p),bytes=p.stat().st_size,mtime=datetime.fromtimestamp(p.stat().st_mtime,timezone.utc).isoformat()) for p in recent]))
for request in pending_generations:
 matching=[(app,a) for app,a in apps.items() if any(request['evidence'].startswith(run+'/') for run in a['runs'])]
 assert len(matching)==1
 app,a=matching[0];request.update(app=app,state='segment completed without an emitted verdict' if a['state']=='completed' else 'in flight')
for app,a in apps.items():a['requests_without_verdict']=sum(r['app']==app for r in pending_generations)
capture(RAW/'entry.log');capture(RAW/'launch.pid')
report=dict(collected=datetime.now(timezone.utc).isoformat(),launch=launch,job_present=Path('/proc/'+str(launch['pid'])).exists(),apps=apps,requests_without_verdict=pending_generations,scope='Denominator is emitted per-program verdicts so far, not expected programs. Pending/unstarted programs have no inferred verdict. Completed functional status is not stock-verifier acceptance. Frozen10s check diagnostics are not performance measurements.')
(OUT/'summary.json').write_text(json.dumps(report,indent=2)+'\n');(OUT/'verdicts.json.gz').write_bytes(gzip.compress((json.dumps(programs,indent=2)+'\n').encode(),mtime=0));tsv=['app\tname\tsource_prog_id\tb_stock_passed\tb_prog_id\tfailure_class\tlast_verifier_line']
for v in programs:tsv.append('\t'.join(str(v.get(k,'')).replace('\t',' ').replace('\n',' ') for k in ['app','name','source_prog_id','b_stock_passed','b_prog_id','failure_class','last_verifier_line']))
(OUT/'programs.tsv').write_text('\n'.join(tsv)+'\n')
with tarfile.open(OUT/'check-logs.tar.gz','w:gz') as t:
 for name,b in sorted(snapshots.items()):
  info=tarfile.TarInfo(name.lstrip('/'));info.size=len(b);t.addfile(info,io.BytesIO(b))
with tarfile.open(OUT/'check-logs.tar.gz') as t:
 for m in t:assert t.extractfile(m).read()==snapshots['/'+m.name]
(OUT/'log-manifest.json').write_text(json.dumps({p:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest()) for p,b in snapshots.items()},indent=2)+'\n')
image=json.loads((OUT/'image-acceptance.json').read_text());lines=['# x86 per-program verification, 2026-12-01','',f"Image `{image['image']}`; source/build details in `image-receipt.json` and `image-acceptance.json`. All112 native P objects match the original producer used by d295. All119 staged P files match the retained manifest and stay unchanged before/after rebuild. Saved export is a regular file; all419 managed payload hashes verified.",'',f"Direct frozen `make check CPUS=16-19`; job `{launch['pid']}`; raw `{RAW}`. Default all6 apps, one10s sample each, stats on. CPUs0-7 and timing untouched.",'',f"Snapshot {report['collected']}; job present: {report['job_present']}. Totals below count emitted verdicts only.",'','| App | Passed / emitted verdicts | Requests without verdict | State | Failure classes by last verifier line |','|---|---:|---:|---|---|']
for app,a in apps.items():lines.append('| '+app+' | '+str(a['passed'])+' / '+str(a['total'])+' | '+str(a['requests_without_verdict'])+' | '+a['state']+' | '+('; '.join(k+': '+str(v) for k,v in a['top_failure_classes'].items()) or 'none observed')+' |')
lines+=['','Full per-program verdicts: `verdicts.json.gz`; compact rows: `programs.tsv`; exact last-line tallies: `summary.json`; lossless captured shim/entry/result logs: `check-logs.tar.gz`, with SHA256 inventory in `log-manifest.json`. A running app may have an incomplete final log record; parse errors are recorded, not counted as verdicts.','', 'Producer-source caveat: an active ARM worker edited shared `native_link/src/main.rs` during the build (`concurrent-arm-source.diff`). The linker executable and all other captured producer files stayed unchanged. The build controller retained its strict source-assertion failure; independent saved-image inspection established payload acceptance. No production source or frozen framework was edited by this task. Pending request metadata/command logs are in the log archive and summary; large MIR/B artifacts remain raw. Completed large runs were moved losslessly under /var/tmp/kprog-tmp/x86verify/corpus-results with canonical symlinks; see raw-relocation.json.']
(OUT/'README.md').write_text('\n'.join(lines)+'\n');print(json.dumps({a:{k:v for k,v in d.items() if k in ['passed','total','state','top_failure_classes','parse_errors']} for a,d in apps.items()}))
