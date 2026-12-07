from pathlib import Path
import json, re, hashlib
raw = Path('/workspaces/kprog-raw/arange171')
worktree = Path('/var/tmp/kprog-worktrees/kprog-arange171')
records = [(f, json.loads(f.read_text())) for f in (raw/'clang').glob('*.json')]
summary = {'task':'arange172', 'source':json.loads((raw/'source.json').read_text()),
           'generation_rc':(raw/'generation.rc').read_text().strip(),
           'generation_log':str(raw/'generation.log'),
           'aggregate_results_tsv':'absent; individual gen.json records retained',
           'requests':[]}
for f in sorted(raw.glob('*-memory.json')):
    memory = json.loads(f.read_text())
    key = memory['request']; post = key.split('-post-')[1]; post = 'post-' + post
    result = json.loads((raw/'gen'/key/'gen.json').read_text())
    clang_file, clang = next((cf, c) for cf, c in records
        if '-stop-before=prologepilog' in c['command'] and '/'+post+'/' in ' '.join(c['command']))
    samples = [json.loads(line) for line in (raw/(post+'-measurements.jsonl')).read_text().splitlines()]
    stages = []
    for sample in samples[-3:]:
        stages.append({k:v for k,v in sample.items() if k in ['command','returncode','seconds','max_rss_kib']})
    observed=[]
    for profile in (raw/'profiles'/post).glob('*.json'):
        pdata=json.loads(profile.read_text()); log=profile.with_suffix('.log')
        if not log.exists(): continue
        events=[]
        for line in log.read_text().splitlines():
            match=re.search(r'Running pass: (.*?) on trusted_arm64_arm64_sim_xdp \((\d+) instructions\)',line)
            if match: events.append({'event':line,'instructions':int(match[2]),'pass':match[1]})
        if events: observed.append((pdata['started'],str(log),events))
    _, last_log, last_events = sorted(observed)[-1]
    before_mir = Path(clang['command'][clang['command'].index('-o')+1])
    trace = result.get('error_head','').split('commands.jsonl:')[0].strip()
    row = dict(request=post, application=result['app'], status=result['status'],
        source_commit=result['source_commit'], source_content=result['source_content'],
        generation_seconds=memory['generation_seconds'], peak_process_rss_kib=memory['peak_process_rss_kib'],
        peak_process_virtual_kib=memory['peak_process_virtual_kib'], peak_tree_rss_kib=memory['peak_tree_rss_kib'],
        generation_deadline_reached=memory.get('deadline_reached',False), backend_record=str(clang_file),
        backend_seconds=clang['seconds'], backend_peak_rss_kib=clang['max_rss_kib'], backend_returncode=clang['returncode'],
        final_region_stages=stages, last_entry_ir_log=last_log, last_entry_ir_events=last_events[-2:],
        maximum_observed_entry_ir_instructions=max(e['instructions'] for _,_,es in observed for e in es),
        failure_trace=trace, before_mir_retained=before_mir.exists(), final_entry_frame=None, final_helper_frame=None,
        rounded_chain=None, frame_note='Final bytecode and frame layout were not emitted.',
        comparison='not run: final bytecode absent', claim='not run', load='not run', verifier_verdict=None)
    summary['requests'].append(row)
source=worktree/'kprog/frame_webs.py'; lines=source.read_text().splitlines()
summary['failure_source']={'path':'kprog/frame_webs.py','commit':summary['source']['source_commit'],
    'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
    'lines':[{'line':i+1,'text':lines[i]} for i in range(178,202)],
    'measurement':'post-pzCbRM failed at line 196 computing byte liveness; post-3JT6pR and post-7d0EC6 report pack_frame_webs without an inner line; post-fSeJSO reports FileExistsError in generation error recovery.'}
for out in [Path('/workspaces/kprog-raw/arange172/generation-summary.json'),Path('/workspaces/repository/kprog/results/verify-tasks/arange172/generation-summary.json')]:
    out.write_text(json.dumps(summary,indent=2)+'\n')
for row in summary['requests']:
    print(row['request'],row['generation_seconds'],row['peak_process_rss_kib'],round(row['backend_seconds'],3),row['last_entry_ir_events'][-1]['instructions'],row['failure_trace'].splitlines()[-1])
