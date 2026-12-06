from pathlib import Path
import time,subprocess,json,bisect,re,os,signal,traceback,datetime
R=Path('/workspaces/kprog-raw/aframe246/diagnostic-aframe248')
try:
 deadline=time.monotonic()+1500
 while not (R/'aframe248-diagnostic-result.tar.gz').exists():
  if time.monotonic()>deadline:raise TimeoutError('diagnostic archive not collected in 25 minutes')
  time.sleep(5)
 subprocess.run(['python3',str(R/'analyze.py')],stdin=subprocess.DEVNULL,check=True)
 h=json.loads((R/'histogram.json').read_text());btf=json.loads((R/'btf-map.json').read_text());source=Path('/var/tmp/kprog-tmp/aframe248/post-HZ4h1r.c').read_text().splitlines();base=btf['main_slots'];mapping=[]
 for v in h['top']:
  n=v['B'];sec='.text' if n>=base else 'kprobe/trusted';idx=n-base if n>=base else n;rows=btf['sections'][sec];q=bisect.bisect_right([r['B'] for r in rows],idx)-1;r=dict(rows[q]);r.update(absolute_B=n,section=sec,visits=v['visits'],differing_registers_or_slots=list(v['differing']))
  if r['file'].endswith('.c'):
   at=r['line'];r['source_exact']=at<=len(source) and source[at-1]==r['text'];r['P']=next((s.strip() for s in reversed(source[max(0,at-180):at]) if re.match(r'arm64_l_[0-9a-f]+:',s)),None)
  mapping.append(r)
 summary=dict(finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),request='arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r',source_commit='de4b93ea1dbcb2986d3dead2c35a4d319871351e',diagnostic_only=True,indexed_verdict_unchanged=True,diagnostic_identity=json.loads((R/'diagnostic/identity.json').read_text()),captured_instruction_visits=h['captured_instruction_visits'],distinct_instructions=h['distinct_instructions'],hotspots=mapping)
 (R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 (R/'analysis.done').write_text(summary['finished_utc']+'\n')
 print('diagnostic analyzed',h['captured_instruction_visits'],h['distinct_instructions'],flush=True)
except Exception:
 (R/'analysis-error.txt').write_text(traceback.format_exc());raise
finally:
 pid=int((R/'server.pid').read_text());os.kill(pid,signal.SIGTERM)
