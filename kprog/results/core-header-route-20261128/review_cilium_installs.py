"""Account for the two images' Cilium install events using original kernel identities."""
from pathlib import Path
import collections, datetime, hashlib, json, re, subprocess, tarfile

ROOT = Path('/workspaces/repository')
OUT = Path(__file__).resolve().parent
DEST = OUT / 'cilium-install-ledger-comparison.json'
assert not DEST.exists()
old_file = ROOT / 'kprog/results/native-ebpf-alignment-20261128/current-six-app-check/cases/cilium__agent/review.json'
old = json.loads(old_file.read_text())
current_file = OUT / 'x86-check-final-review.json'
current = json.loads(current_file.read_text())
new_case = next(x for x in current['apps'] if x['app'] == 'cilium/agent')
wanted = 'corpus/results/x86_kvm_corpus_20261128_195242_234767/details/shim-logs/cilium__agent.post_rejit.log'
parts = [OUT / row['name'] for row in json.loads((OUT / 'x86-check-archive.json').read_text())['parts']]
cat = subprocess.Popen(['cat', *map(str, parts)], stdout=subprocess.PIPE)
decoder = subprocess.Popen(['zstd', '-dc'], stdin=cat.stdout, stdout=subprocess.PIPE)
cat.stdout.close()
text = None
with tarfile.open(fileobj=decoder.stdout, mode='r|') as archive:
    for item in archive:
        if item.name == wanted:
            text = archive.extractfile(item).read().decode()
decoder.stdout.close()
assert decoder.wait() == 0 and cat.wait() == 0 and text is not None
assert hashlib.sha256(text.encode()).hexdigest() == new_case['native']['sha256']
infos, new_rows, load_counts = {}, [], collections.Counter()
for number, line in enumerate(text.splitlines(), 1):
    prefix = re.match(r'^\[([\d.]+) pid=(\d+) tid=(\d+)\] (.*)', line)
    if not prefix:
        continue
    tm, pid, tid, message = prefix.groups()
    match = re.match(r'BPF_PROG_LOAD type=\d+ \([^)]*\) name=(\S*) insn_cnt=', message)
    if match:
        load_counts[match[1]] += 1
    match = re.match(r'native-loader jit-info (original|native) fd=(\d+) id=(\d+) type=(\d+) name=(\S*) tag=(\S+) jited_len=(\d+) xlated_len=(\d+)', message)
    if match:
        role, fd, ident, typ, name, tag, jit, xlat = match.groups()
        infos[(pid, tid, role, fd)] = dict(id=int(ident), type=int(typ), name=name, tag=tag, jited_len=int(jit), xlated_len=int(xlat))
    match = re.match(r'native-loader replaced prog=(\S*) original_fd=(\d+) native_fd=(\d+)', message)
    if match:
        name, original_fd, native_fd = match.groups()
        new_rows.append(dict(line=number, time=float(tm), pid=int(pid), tid=int(tid), name=name, original_fd=int(original_fd), native_fd=int(native_fd), original=infos[(pid, tid, 'original', original_fd)], native=infos[(pid, tid, 'native', native_fd)]))
old_rows = [x for x in old['native_requests']['requests'] if x['status'] == 'installed']
assert len(old_rows) == 135 and len(new_rows) == 99
assert old['native_requests']['success_id_associations_complete']
identity = lambda row: (row['name'], row['original']['type'], row['original']['tag'], row['original']['xlated_len'])
old_counts, new_counts = collections.Counter(map(identity, old_rows)), collections.Counter(map(identity, new_rows))
old_names, new_names = collections.Counter(x['name'] for x in old_rows), collections.Counter(x['name'] for x in new_rows)
starts = [float(x) for x in re.findall(r'^\[([\d.]+) .*cmd=measure_start', text, re.M)]
ends = [float(x) for x in re.findall(r'^\[([\d.]+) .*cmd=measure_finish', text, re.M)]
assert len(starts) == len(ends) == 1
windows = dict(old=(old['phases']['post_rejit']['window']['start'], old['phases']['post_rejit']['window']['end']), current=(starts[0], ends[0]))

def timeline(rows, window):
    return dict(window=window, before=sum(x['time']<window[0] for x in rows), during=sum(window[0]<=x['time']<=window[1] for x in rows), after=sum(x['time']>window[1] for x in rows))

groups = []
for key in sorted(old_counts.keys() | new_counts.keys()):
    a, b = [x for x in old_rows if identity(x)==key], [x for x in new_rows if identity(x)==key]
    groups.append(dict(name=key[0], type=key[1], original_tag=key[2], original_xlated_len=key[3], old_count=len(a), current_count=len(b), difference=len(a)-len(b), old_events=[dict(line=x['line'], time=x['time'], original_id=x['original']['id'], native_id=x['native']['id']) for x in a], current_events=[dict(line=x['line'], time=x['time'], original_id=x['original']['id'], native_id=x['native']['id']) for x in b]))
active = {}
for version, rows, programs in [('old', old_rows, list(old['phases']['post_rejit']['programs'].values())), ('current', new_rows, new_case['phases']['post_rejit']['programs'])]:
    by_native = {x['native']['id']: x for x in rows}
    active[version] = [dict(counter=x, original_identity=identity(by_native[x['id']])) for x in programs if x['run_cnt_delta']>0]
result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), followed='Coordinator2026-11-28T20:17Z supplement to15:52Z', old_image=old['image'], current_image=current['image'], sources=dict(old_review=str(old_file), old_review_sha256=hashlib.sha256(old_file.read_bytes()).hexdigest(), current_review=str(current_file), current_review_sha256=hashlib.sha256(current_file.read_bytes()).hexdigest(), current_archived_log=wanted, current_log_sha256=hashlib.sha256(text.encode()).hexdigest()), old_install_events=len(old_rows), current_install_events=len(new_rows), old_original_identities=len(old_counts), current_original_identities=len(new_counts), identical_observed_original_identity_sets=old_counts.keys()==new_counts.keys(), identities=groups, name_multiplicities=[dict(name=name, old=old_names[name], current=new_names[name], difference=old_names[name]-new_names[name], current_agent_prog_load_attempts=load_counts[name]) for name in sorted(old_names.keys()|new_names.keys())], all_current_application_name_load_attempts_accounted=all(load_counts[name]==count for name,count in new_names.items()), other_current_load_attempts={name:count for name,count in load_counts.items() if name not in new_names}, install_timelines=dict(old=timeline(old_rows,windows['old']), current=timeline(new_rows,windows['current'])), measured_active_native_programs=active)
result['all_current_identities_present_before_measurement'] = all(min(x['time'] for x in new_rows if identity(x)==key)<windows['current'][0] for key in new_counts)
result['measured_active_original_identity_multisets_equal'] = collections.Counter(tuple(x['original_identity']) for x in active['old']) == collections.Counter(tuple(x['original_identity']) for x in active['current'])
result['limits'] = ['Identities are observed kernel name/type/tag/xlated_len tuples, not a claim of byte-for-byte metadata or semantic equivalence.', 'The36event difference is repeated loads of existing identities, not a missing observed original BPF identity or native install rejection. All99 current app-name load attempts have matching original/native terminal events.', 'Exact reason the asynchronous agent regenerated fewer host programs is not captured; before/during/after timelines are retained instead of inventing a trigger.', 'Other named/unnamed capability-probe attempts are reported separately; this does not assert native coverage of every probe or zero-count/internal program.', 'Measured hot native programs are joined to their actual original identities; packet/work evidence is in the terminal review. No performance claim.']
DEST.write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('old_install_events','current_install_events','old_original_identities','current_original_identities','identical_observed_original_identity_sets','all_current_application_name_load_attempts_accounted','install_timelines')},indent=2))
