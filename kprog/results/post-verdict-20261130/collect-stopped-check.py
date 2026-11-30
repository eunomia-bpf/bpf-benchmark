"""Collect the coordinator-stopped 152127 check; never start a guest."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, re, tarfile
ROOT = Path('/workspaces/repository')
HERE = Path(__file__).resolve().parent
RAW = Path('/workspaces/kprog-raw/perf/post-verdict-20261130/llc-helper-frozen-check-20261130T173438Z')
LOGS = Path('/workspaces/kprog-raw/one-image-runs')
PIDS = [152127,152137,152140,157549,157582,157583,157584,157601]
RUNS = {
 'otel': ('20261130T173439Z-check-otelcol-ebpf-profiler_profiling.log','x86_kvm_corpus_20261130_173554_727450'),
 'bcc': ('20261130T175311Z-check-bcc_set.log','x86_kvm_corpus_20261130_175426_353734'),
 'cilium': ('20261130T175605Z-check-cilium_agent.log','x86_kvm_corpus_20261130_175726_368797'),
 'tetragon': ('20261130T180307Z-check-tetragon_observer.log','x86_kvm_corpus_20261130_180422_210022')}
def sha(p):
 with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def verdicts(path):
 text=path.read_text(); starts=list(re.finditer('kprog-verdict ',text)); rows=[]
 for i,m in enumerate(starts):
  fragment=text[m.end():starts[i+1].start() if i+1<len(starts) else len(text)]
  method='raw JSON prefix'
  try: value=json.JSONDecoder().raw_decode(fragment)[0]
  except json.JSONDecodeError:
   # The loader and shim share this retained sink. Shim records can split
   # a large verdict's write. Preserve the original bytes in the archive;
   # remove only its explicit timestamp/PID/TID record and physical newline.
   fragment=re.sub(r'\[[0-9.]+ pid=\d+ tid=\d+\][^\n]*(?:\n|$)','',fragment).replace('\n','')
   value=json.JSONDecoder().raw_decode(fragment)[0]
   method='removed interleaved shim records and physical newlines'
  value['log_offset']=m.start(); value['parse_method']=method
  pat=r'native-loader jit-info original fd=\d+ id='+str(value['source_prog_id'])+r' type=(\d+) name=(\S+) tag=(\S+)'
  matches=set(re.findall(pat,text)); assert len(matches)==1,(path,value['source_prog_id'],matches)
  typ,name,tag=matches.pop();value.update(prog_type=int(typ),name=name,original_bpf_tag=tag)
  rows.append(value)
 return rows
def reason(v):
 if v['b_stock_passed']:return 'stock verifier accepted'
 error=v['verification_error']
 for needle,label in [('offset is outside of the packet','packet offset'),('dereference of modified ctx ptr','modified ctx pointer'),("invalid mem access 'scalar'",'scalar provenance'),('invalid write to stack','stack write'),('only read is supported','readonly write'),('math between map_value pointer and register with unbounded min value','unbounded map-value arithmetic'),('unbounded memory access','unbounded memory'),('jumps is too complex','jump sequence'),('invalid func unknown','unknown helper'),('infinite loop detected','infinite loop')]:
  if needle in error:return label
 return error.split('\n')[0]
def collect():
 assert all(not Path(f'/proc/{pid}').exists() for pid in PIDS)
 controller=json.loads((RAW/'controller.json').read_text());assert controller['status'] is None
 report=dict(collected_at=datetime.now(timezone.utc).isoformat(),order='COORDINATOR 2026-11-30T19:01Z;19:12Z',
  controller=controller,original_controller_preserved=True,terminated_processes=PIDS,all_exact_pids_observed_absent=True,
  completion='externally terminated during Tetragon; not a completed six-app check',apps={},unstarted_apps=['tracee','katran'])
 paths=[Path(__file__),RAW/'controller.json',RAW/'check-entry.log',RAW/'outer.log',RAW/'launch.json']
 for app,(entry,run) in RUNS.items():
  base=ROOT/'corpus/results'/run
  shims=list((base/'details/shim-logs').glob('*post_rejit.log'));assert len(shims)==1
  rows=verdicts(shims[0]);result=base/'details/result.json';progress=base/'details/progress.json'
  report['apps'][app]=dict(run=str(base),entry_log=str(LOGS/entry),result_present=result.is_file(),
   progress=json.loads(progress.read_text()) if progress.exists() else None,
   verdict_count=len(rows),b_stock_passed=sum(v['b_stock_passed'] for v in rows),
   reason_counts=dict(Counter(reason(v) for v in rows)),recovered_interleaved_verdicts=sum(v['parse_method']!='raw JSON prefix' for v in rows),verdicts=rows)
  paths += [LOGS/entry]+[p for p in base.rglob('*') if p.is_file()]
 assert all(report['apps'][a]['result_present'] for a in ['otel','bcc','cilium'])
 assert not report['apps']['tetragon']['result_present']
 paths=sorted(set(paths));archive=HERE/'llc-helper-stopped-check-full-logs.tar.gz'
 expected={str(p).lstrip('/'):dict(bytes=p.stat().st_size,sha256=sha(p)) for p in paths}
 with tarfile.open(archive,'w:gz') as t:
  for p in paths:t.add(p,arcname=str(p).lstrip('/'),recursive=False)
 with tarfile.open(archive) as t:
  actual={m.name:dict(bytes=m.size,sha256=hashlib.sha256(t.extractfile(m).read()).hexdigest()) for m in t if m.isfile()}
 assert actual==expected
 report['archive']=dict(path=str(archive.relative_to(ROOT)),bytes=archive.stat().st_size,sha256=sha(archive),members=len(actual),readback_equal=True)
 report['scope']='Retained per-program B verdicts only. Original P installed regardless of B verdict. Completed app status is not verifier acceptance; Tetragon is partial. No x86 guest or timing started. Source program IDs and tags identify this run, not identical inputs across historical runs.'
 (HERE/'llc-helper-stopped-check.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(dict(apps={a:{k:v for k,v in r.items() if k in ['verdict_count','b_stock_passed','reason_counts','result_present','recovered_interleaved_verdicts']} for a,r in report['apps'].items()},archive=report['archive'])))

if __name__ == "__main__":
 collect()
