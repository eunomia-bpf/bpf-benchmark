from pathlib import Path
import io, json, tarfile, hashlib

raw = Path('/workspaces/kprog-raw/atetframe344')
source = Path('/workspaces/kprog-raw/atetframe342/atetframe342-001-input.tar.gz')
old_prefix, prefix = 'kprog-raw/atetframe342', 'kprog-raw/atetframe344'
phase = 'atetframe344-001'
files = {}
with tarfile.open(source) as archive:
    for member in archive.getmembers():
        if member.isfile() and not member.name.endswith('-identity.json'):
            name = member.name.replace(old_prefix, prefix).replace('atetframe342-001.tsv', phase + '.tsv')
            files[name] = (archive.extractfile(member).read(), member.mode)
request_name = prefix + '/' + phase + '.tsv'
row = files[request_name][0].decode().rstrip('\n').split('\t')
key = row[0] + '-' + row[2]
base = prefix + '/gen/' + key
art_name = base + '/artifacts.json'
art = json.loads(files[art_name][0])
old_paths = {name: art.get(name) for name in ('native_object', 'native_proof_object', 'simulator_object')}
art.update(native_object=row[4], native_proof_object='/workspaces/' + base + '/trusted_arm64.proof.o', simulator_object='/workspaces/' + base + '/trusted_arm64.bpf.o')
files[art_name] = (json.dumps(art, indent=2).encode() + b'\n', files[art_name][1])
observed = {name: {'path': art[name], 'shipped': art[name].removeprefix('/workspaces/') in files} for name in old_paths}
identity = {'phase': phase, 'keys': [key], 'files': {name: hashlib.sha256(data).hexdigest() for name, (data, _) in files.items()}}
files[prefix + '/' + phase + '-identity.json'] = (json.dumps(identity, indent=2).encode() + b'\n', 420)
output = raw / (phase + '-input.tar.gz')
with tarfile.open(output, 'w:gz') as archive:
    for name, (data, mode) in sorted(files.items()):
        member = tarfile.TarInfo(name)
        member.size, member.mode = len(data), mode
        archive.addfile(member, io.BytesIO(data))
obj = raw / 'trusted_arm64.bpf.o'
obj.write_bytes(files[base + '/trusted_arm64.bpf.o'][0])
evidence = {'request': row[2], 'candidate_source': '38d9aa56e153c2cefb166d5474210499176a434e', 'prior_archive': str(source), 'prepared_archive': str(output), 'prepared_archive_sha256': hashlib.sha256(output.read_bytes()).hexdigest(), 'prior_artifact_paths': old_paths, 'prepared_artifact_paths': observed, 'bytecode_sha256': hashlib.sha256(obj.read_bytes()).hexdigest(), 'bytecode_changed': False, 'new_claims': 0, 'new_loads': 0, 'checker_verdict': None, 'first_refusal_instruction': None, 'processed': None, 'jump_count': None, 'cause': 'Archive objects were staged under atetframe342, while artifact paths referenced atetframe340.', 'next': 'Use the prepared archive in a fresh Spark output directory with prefix kprog-raw/atetframe344 and phase atetframe344-001; check the shared verdict index before the first actual checker load.'}
(raw / 'transfer-evidence.json').write_text(json.dumps(evidence, indent=2) + '\n')
(raw / (phase + '-identity.json')).write_text(json.dumps(identity, indent=2) + '\n')
print(json.dumps({'members': len(files), 'runtime_paths': observed, 'bytecode_changed': False, 'claims': 0, 'loads': 0}, indent=2))
