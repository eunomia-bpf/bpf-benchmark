"""Record native instruction anchors and retained per-object checker evidence."""
from pathlib import Path
import hashlib
import json
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[4]
RAW = Path('/workspaces/kprog-raw/xtype1')
PRIOR = Path('/workspaces/kprog-raw/xtable2/interval-domain')
TOOLS = Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0, str(ROOT / 'kprog/x86'))
import trusted_specializer as specializer

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

prior = json.loads((PRIOR / 'comparisons.json').read_text())
baseline = {r['post']: r for r in json.loads(
    Path('/workspaces/kprog-raw/xtable2/instruction-evidence.json').read_text())}
anchors = {0x1bda, 0x1be1, 0x1be5, 0x1be8, 0x1bf3, 0x1bf9,
           0x1c0f, 0x1c16, 0x1c1c, 0x1c20, 0x1c22, 0x1c26,
           0x1c29, 0x1c2f, 0x1c35, 0x1c38, 0x1c3b,
           0x1ca2, 0x1cab, 0x1cae, 0x1cb5,
           0x1cd7, 0x1cda, 0x1ce2, 0x1ce5, 0x1ceb, 0x1cee,
           0x1d65, 0x1d68, 0x1d6e, 0x1d71, 0x1d77,
           0x1d79, 0x1d80, 0x1d86, 0x1d8a, 0x1d95, 0x1d97}
evidence = []
for rec in prior:
    directory = Path(rec['object']).parent
    instructions, _, _, readonly = specializer.gen.parse_native_linked_program(
        'trusted_x86', directory)
    table, = readonly.values()
    table = list(struct.unpack('<16I', table))
    native = [{'P': hex(i.addr), 'instruction': i.raw}
              for i in instructions if i.addr in anchors]
    proof = directory / 'trusted_x86.proof.o'
    evidence.append(dict(
        post=rec['post'], proof_sha256=sha(proof), native_instructions=native,
        proof_matches_baseline=sha(proof) == baseline[rec['post']]['proof_sha256'],
        table=table, type11=dict(dereference_bit=(0xa880 >> 11) & 1,
                                fixed_copy_bit=(0x177e >> 11) & 1,
                                pointer_load='P0x1c22', dispatch='P0x1cd7/1cda',
                                loop_index_interval=[0, 4094],
                                source_extent_established=False,
                                source_fact='The map word loaded at P0x1c22 has no declared pointee extent; P0x1d65/1d6e test its sign.'),
        type14=dict(dereference_bit=(0xa880 >> 14) & 1,
                    fixed_copy_bit=(0x177e >> 14) & 1,
                    size=table[14], source_map_offset=152, source_map_size=200,
                    first_excess_index=48, read_width=8, read='P0x1ca2'),
        earlier_dispatch=baseline[rec['post']]['dispatch_registers'],
        retained_source_commit=rec['generation']['source_commit'],
        retained_B=rec['object'], retained_verdict=rec['verdict'], retained_log=rec['log']))
(RAW / 'instruction-evidence.json').write_text(json.dumps(evidence, indent=2)+'\n')

if (RAW / 'comparisons.json').exists():
    records = json.loads((RAW / 'comparisons.json').read_text())
    summaries = []
    for rec in records:
        item = {k: rec.get(k) for k in ['post', 'object', 'previous_B', 'comparison',
                                       'action', 'verdict', 'log']}
        item['source_commit'] = rec['generation']['source_commit']
        item['verification_commit'] = subprocess.check_output(
            ['git', '-C', str(ROOT), 'log', '-1', '--format=%H', '--', 'kprog/verify'],
            stdin=subprocess.DEVNULL, text=True).strip()
        if rec.get('log'):
            item['vlog'] = subprocess.check_output(
                ['python3', str(TOOLS / 'vlog.py'), rec['log']],
                stdin=subprocess.DEVNULL, text=True).strip()
        proof = Path(rec['object']).parent / 'trusted_x86.proof.o'
        old = next(e for e in evidence if e['post'] == rec['post'])
        item['proof_matches_baseline'] = sha(proof) == old['proof_sha256']
        summaries.append(item)
    (RAW / 'verifier-summary.json').write_text(json.dumps(summaries, indent=2)+'\n')
    for item in summaries:
        print(item['post'], item['action'], item['verdict'])
else:
    print('Native evidence recorded for', len(evidence), 'requests')
