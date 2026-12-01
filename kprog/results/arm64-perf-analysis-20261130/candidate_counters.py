#!/usr/bin/env python3
"""Associate candidate selectors with retained counters; never infer tail activity."""
from pathlib import Path
from io import StringIO
import collections, csv, hashlib, json, subprocess
OUT=Path(__file__).resolve().parent
REF='39429c22890e4fdc26bcd0df6e3126d3c079e414'
BASE='kprog/results/arm64-perf-analysis-20261130/'
PAYLOAD='016104dc8ab42951b9dd84db29dfd009d1a11773'
def get(ref,path,repo=None):
    cmd=['git'] + (['-C',repo] if repo else []) + ['show',ref+':'+path]
    return subprocess.check_output(cmd,stdin=subprocess.DEVNULL)
def sha(b):return hashlib.sha256(b).hexdigest()
def table(name):return list(csv.DictReader(StringIO(get(REF,BASE+name).decode()),delimiter='\t'))
def write(name,rows):
    with (OUT/name).open('w') as f:
        w=csv.DictWriter(f,rows[0].keys(),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
counters=table('program-counters.tsv'); ledger_sha=sha(get(REF,BASE+'program-counters.tsv'))
candidates=table('lse-entry-extra-candidates.tsv'); totals={r['app']:int(r['native_calls']) for r in table('app-totals.tsv') if r['arch']=='arm64'}
payload=json.loads(get(PAYLOAD,'kprog/results/arm64-offstack-20261130/post-loader-refresh-payloads.json'))
apps={'cilium':'Cilium','otelcol-ebpf-profiler':'OTel','tetragon':'Tetragon','tracee':'Tracee'}
rows=[]
for candidate in candidates:
    app=candidate['app']; manifest=Path(candidate['object']).parent/'manifest.json'; data=manifest.read_bytes()
    if sha(data)!=candidate['manifest_sha256'] or sha(data)!=payload['native_p']['native_after_sha256'][app+'/manifest.json']:
        raise ValueError('manifest identity changed: '+app)
    entries=json.loads(data)['objects']
    selected=[r for r in entries if r.get('native_object')==Path(candidate['object']).name and r.get('symbol')==candidate['entry']]
    if not selected:raise ValueError('candidate has no explicit manifest selector')
    names={r['program'] for r in selected}
    observed=[r for r in counters if r['source']=='arm64-'+apps[app] and r['phase']=='post_rejit' and r['program'] in names]
    def type_matches(record):
        for selector in selected:
            if selector['program']!=record['program']:continue
            if 'prog_type' not in selector:return True
            if selector['prog_type']!=6:raise ValueError('unsupported explicit candidate type; do not guess')
            if record['type']=='xdp':return True
        return False
    compatible=[r for r in observed if type_matches(r)]
    calls=sum(int(r['run_cnt']) for r in compatible)
    included=sum(int(r['run_cnt']) for r in compatible if r['included']=='1')
    if not observed:kind='no same-name counter rows in retained native phase'
    elif not compatible:kind='same-name rows exist but explicit candidate prog_type differs'
    elif calls:kind='positive selector-associated entry counters; actual P selection unproved'
    else:kind='compatible selector counters are zero; tail execution unknown'
    selector_options={(r.get('native_object'),r.get('symbol')) for r in entries if r.get('program') in names}
    rows.append(dict(app=app,entry=candidate['entry'],candidate_object=candidate['object'],candidate_object_sha256=candidate['object_sha256'],manifest_sha256=sha(data),candidate_selectors=json.dumps(selected,sort_keys=True),same_name_manifest_object_symbol_options=len(selector_options),counter_commit=REF,counter_ledger_sha256=ledger_sha,named_counter_instances=len(observed),compatible_counter_instances=len(compatible),explicit_type_rejected_instances=len(observed)-len(compatible),compatible_records=json.dumps([{k:r[k] for k in ('id','program','type','run_cnt','run_time_ns','included','original_tag','installed_bytes')} for r in compatible],sort_keys=True),compatible_counter_calls=calls,compatible_counter_time_ns=sum(int(r['run_time_ns']) for r in compatible),included_counter_calls=included,included_app_call_pct=round(100*included/totals[apps[app]],9),classification=kind,scope='name/explicit-type association only; map/helper selector constraints and installed P not resolved; zero/absent counters do not prove no tail execution or saving'))
write('c1-candidate-counter-scope.tsv',rows)
sources=[]
for role,repo,ref,path,lo,hi in [
 ('tail counter caveat','.',REF,'rejit/docs/evaluation.md',299,319),
 ('outer program timing/stat update','vendor/linux-framework','83e0fabe355d6cf682ba9ce2bb575f1ee1214a16','include/linux/filter.h',700,725),
 ('native ARM tail jump','.', '3f247892823da630fdedfcf858abfedce82897ba','kprog/x86/native_lab/native_link/src/main.rs',1470,1512),
 ('C1 entry-only kernel gate','.', '3f247892823da630fdedfcf858abfedce82897ba','kprog/x86/native_lab/native_link/src/main.rs',2332,2343),
]:
    data=get(ref,path,None if repo=='.' else repo); lines=data.splitlines(keepends=True); block=b''.join(lines[lo-1:hi])
    sources.append(dict(role=role,repository=repo,revision=ref,path=path,source_sha256=sha(data),first_line=lo,last_line=hi,block_sha256=sha(block),scope='source accounting/transfer rule only; no actual run11 tail graph, dynamic target frequencies or emitted C1 proof'))
write('counter-scope-sources.tsv',sources)
print('CLASSIFICATIONS',dict(collections.Counter(r['classification'] for r in rows)))
for r in rows:
    if int(r['compatible_counter_calls']):print('POSITIVE',r['app'],r['entry'],r['compatible_counter_calls'],r['included_app_call_pct'])
print('No target/P/tool/runtime execution; retained counters and committed source only')
