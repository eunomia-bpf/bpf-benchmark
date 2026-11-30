#!/usr/bin/env python3
"""Collect the superseded check and independently inspect its replacement export."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import hashlib, io, json, os, subprocess, tarfile
ROOT = Path('/workspaces/repository')
DEST = ROOT/'kprog/results/post-verdict-20261130'
OLD = Path('/workspaces/kprog-raw/perf/post-verdict-20261130/both-fixes-frozen-check-20261130T131829Z')
BUILD = Path('/workspaces/kprog-raw/perf/post-verdict-20261130/missing-llc-image-20261130T133822Z')
def sha(p):
    with Path(p).open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()
def archive(name, paths):
    p = DEST/name
    paths = sorted(set(paths))
    with tarfile.open(p, 'w:gz') as t:
        for q in paths: t.add(q, arcname=str(q).lstrip('/'), recursive=False)
    with tarfile.open(p) as t:
        assert len(t.getmembers()) == len(paths)
        for m in t:
            assert t.extractfile(m).read() == Path('/'+m.name).read_bytes(), m.name
    return dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size, sha256=sha(p), members=len(paths), readback_equal=True)
assert all(not Path(f'/proc/{p}').exists() for p in [102869,102879,102882,136382,136415,136416,136417,136434])
trace = ROOT/'corpus/results/x86_kvm_corpus_20261130_161919_406763'
shim = trace/'details/shim-logs/tracee__monitor.post_rejit.log'
verdicts = [json.loads(l[len('kprog-verdict '):]) for l in shim.read_text().splitlines() if l.startswith('kprog-verdict ')]
def reason(v):
    error=v.get('verification_error','')
    if "No such file or directory: 'llc-18'" in error: return 'missing llc-18 before BPF load'
    if 'unresolved PC-relative data instruction:' in error: return 'unresolved PC-relative data instruction before BPF load'
    return error
errors = Counter(reason(v) for v in verdicts)
stop = json.loads((OLD/'coordinator-stop.json').read_text())
assert all(not v['b_stock_passed'] and not v['b_prog_id'] for v in verdicts)
old_inputs = [p for p in trace.rglob('*') if p.is_file()]
old_inputs += [OLD/n for n in ['controller.json','check-entry.log','coordinator-stop.json','run-check.py']]
old_inputs += [Path('/workspaces/kprog-raw/one-image-runs/20261130T161759Z-check-tracee_monitor.log'),Path(__file__),DEST/'stop-superseded-check.py']
old_report = dict(at=datetime.now(timezone.utc).isoformat(),order='COORDINATOR2026-11-30T17:17Z',stop=stop,
    exact_processes_observed_absent=True,tracee_run=str(trace),tracee_progress=json.loads((trace/'details/progress.json').read_text()),
    tracee_result_exists=(trace/'details/result.json').exists(),tracee_partial_b_flags=len(verdicts),b_stock_passed=0,
    error_counts=dict(errors),verdicts=verdicts,katran_not_started=True,old_controller_status='externally terminated; original controller.json is preserved with status null',
    archive=archive('superseded-x86-check-full-logs.tar.gz',old_inputs),
    scope='Four completed apps previously published (182 false flags); Tracee partial flags are B generation errors, not stock verifier refusals; exact error_counts distinguish missing llc-18 and unresolved PC-relative instruction. Tracee and the full six-app check did not complete. No success or new performance claim.')
(DEST/'superseded-x86-check.json').write_text(json.dumps(old_report,indent=2)+'\n')
controller = json.loads((BUILD/'controller.json').read_text())
assert controller['status'] == 0 and controller['phase'] == 'image-ready-frozen-check-pending'
export = Path(controller['export']['path']); assert export.is_file() and not export.is_symlink()
assert sha(export) == controller['export']['sha256']
stage = ROOT/'vendor/build/native-bpf/x86/stage'
expected = {'usr/local/lib/bpfrejit/libnative_loader.so':ROOT/'runner/build-llvmbpf/native_loader/libnative_loader.so'}
service_names=set(json.loads((stage/'kprog-service/files.json').read_text()))|{'files.json'}
for p in stage.rglob('*'):
    if 'kprog-service' in p.relative_to(stage).parts and str(p.relative_to(stage/'kprog-service')) not in service_names: continue
    if p.is_file():expected['artifacts/user/native-bpf/x86_64/'+str(p.relative_to(stage))] = p
assert len(expected) == 417, len(expected)
found = {}; layer_records = []; image=json.loads(subprocess.check_output(['docker','image','inspect','bpf-benchmark/kprog:current']))[0]
assert image['Id']==controller['image']
with tarfile.open(export) as saved:
    manifest=json.load(saved.extractfile('manifest.json')); assert len(manifest)==1
    assert manifest[0]['RepoTags']==['bpf-benchmark/kprog:current']
    config=json.load(saved.extractfile(manifest[0]['Config']))
    assert config['architecture']=='amd64' and all(config['config'].get(k)==image['Config'].get(k) for k in config['config'].keys()|image['Config'].keys())
    for layer in manifest[0]['Layers']:
        count=0
        with tarfile.open(fileobj=saved.extractfile(layer),mode='r|*') as t:
            for m in t:
                name=m.name.removeprefix('./').lstrip('/')
                if '/.wh.' in '/'+name:
                    deleted=name.replace('.wh.','')
                    for key in list(found):
                        if key==deleted or key.startswith(deleted+'/'):del found[key]
                if name in expected:
                    assert m.isfile(), (name,m.type)
                    b=t.extractfile(m).read(); h=hashlib.sha256(b).hexdigest()
                    assert h==sha(expected[name]),name
                    found[name]=dict(bytes=len(b),sha256=h,layer=layer);count+=1
        layer_records.append(dict(layer=layer,matched_files=count))
assert set(found)==set(expected),(set(expected)-set(found))
frozen=json.loads(Path('/workspaces/kprog-raw/perf/remove-verification-layer-20261130/frozen-before.json').read_text())
assert all(sha(p)==h for p,h in frozen.items())
assert all(sha(p)==h for p,h in controller['source_sha256'].items())
inputs=[BUILD/n for n in ['controller.json','build-image.py','component-build.log','image-build.log','outer.log','exit-code'] if (BUILD/n).is_file()]+[Path(__file__)]
report=dict(at=datetime.now(timezone.utc).isoformat(),order='COORDINATOR2026-11-30T17:17Z',controller=controller,
    saved_export=dict(path=str(export),bytes=export.stat().st_size,sha256=sha(export),regular=True),
    saved_config_matches_current_image=True,saved_archive_files=found,layers=layer_records,
    saved_resource_files_equal=417,frozen_files_unchanged=len(frozen),source_files_unchanged=len(controller['source_sha256']),
    archive=archive('llc-helper-x86-image-full-logs.tar.gz',inputs),
    scope='Actual saved runtime export inspected layer by layer: loader, 297 service files and 119 P inputs equal current canonical products. Build complete and packaging accepted; per-program stock-verifier outcomes require the frozen check. ARM generator WIP is present in the service bundle but x86 generation uses its x86 specializer. No new source/performance acceptance claim.')
(DEST/'llc-helper-x86-image-completed.json').write_text(json.dumps(report,indent=2)+'\n')
(BUILD/'independent-export-acceptance.json').write_bytes((DEST/'llc-helper-x86-image-completed.json').read_bytes())
with (DEST/'README.md').open('a') as f:
    f.write('\nCoordinator17:17Z superseded old check102869: its exact eight processes were terminated and observed absent, with Tracee partial logs preserved; Katran was not started. Tracee retained '+str(len(verdicts))+' false B flags before cancellation ('+str(dict(errors))+'); no verdict is inferred for a missing flag. These are not completed Tracee results or stock-verifier refusals. The queued117855 image completed17:27:24Z as '+controller['image']+'; independent inspection of the regular saved export matched all417 managed files (loader,297 service resources,119 native inputs), all255 frozen files and10 pinned sources. Full receipts and lossless log archives are retained; a frozen-entry verification check is the next step.\n')
print(json.dumps(dict(tracee_partial_flags=len(verdicts),old_archive=old_report['archive'],image=controller['image'],saved_files=len(found),export=report['saved_export'],build_archive=report['archive'])))
