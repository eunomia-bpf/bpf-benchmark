from pathlib import Path
import hashlib, json, os, shutil, signal, subprocess

R = Path('/workspaces/kprog-raw/agenerr114')
M = Path('/workspaces/repository')
C = Path('/workspaces/.agent-state/kprog-lanes/coordinator')
W = Path('/var/tmp/kprog-worktrees/kprog-agenerr114')
records = json.loads((R / 'records.json').read_text())
x = next(iter(records.values()))
assert x['status'] in ('accepted', 'refused', 'generation-error', 'load-error', 'claim-busy'), x['status']
gain = x['status'] == 'accepted'
action = 'land' if gain else 'drop'
with (R / ('worktree-' + action + '.log')).open('w') as out:
    p = subprocess.run(['bash', str(C / 'wt.sh'), action, 'agenerr114'],
                       stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
assert p.returncode == 0, action
if not (R / 'server-stopped.txt').exists():
    pid = int((R / 'server.pid').read_text())
    cmd = Path('/proc') / str(pid) / 'cmdline'
    if cmd.exists() and str(R / 'loadserver.py').encode() in cmd.read_bytes():
        os.kill(pid, signal.SIGTERM)
    (R / 'server-stopped.txt').write_text('Transfer server stopped.\n')
if x.get('log') and Path(x['log']).exists():
    with (R / 'vlog-summary.txt').open('w') as out:
        subprocess.run(['python3', str(C / 'tools/vlog.py'), x['log']],
                       stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, check=True)
identity = dict(source_commit=x.get('source_commit'), verify_commit=x.get('verify_commit'),
                status=x['status'], mode=x.get('mode'), comparison=x.get('comparison'),
                object=x.get('B'), log=x.get('log'), landed=gain, worktree_action=action)
if x.get('B'):
    identity['object_sha256'] = hashlib.sha256(Path(x['B']).read_bytes()).hexdigest()
(R / 'artifact-identity.json').write_text(json.dumps(identity, indent=2) + '\n')
next_step = ('Include the landed named-request acceptance in the census; retain the indexed verdict.' if gain else
             'Read this candidate indexed refusal with vlog.py. If it reaches the processing limit, take its one diagnostic capture, map its native instruction entries, and inspect the live saved representatives without changing slots 3,4,5,26. Restore the saved candidate chain 20ec30b857,6e90b7f028,becb92095c,a292f0ed8b,8f44b00e5c in a fresh task worktree only when further source changes are needed. Do not repeat the cd39481673 diagnostic.')
text = f'''agenerr114: arm64 Tracee constant packed-tag writes and normalization capture

Tracee named 2/3 -> {3 if gain else 2}/3; post-xKDiTz 0/1 -> {1 if gain else 0}/1.
Production candidate: 8f44b00e5c9b2c085539647e67681e5f35b824d2. Candidate source {x.get('source_commit')}; status {x['status']}; mode {x.get('mode')}; comparison {x.get('comparison')}. Worktree {action} completed.
Restored saved chain as 20ec30b857, 6e90b7f028, becb92095c, a292f0ed8b.

The indexed cd39481673 B remains refused at B37105 after 16777217 processed instructions, stack 368 B. Its first refusal maps through arm64_sim_l_tag_set at verifier_range_shaping.h:228 to generated line 39939, native P0x2e40, TBNZ w8, bit 3. The refusal occurs in the dead-tag normalization before that native test. Reconstructed source matches 3894 embedded BTF lines with zero mismatches.
One permitted diagnostic captured that retained B on Spark1 in a 16 GiB guest with the same Image and verify-b identities. It retained 1650073 instruction visits, 12498 distinct instructions and 46048 full state records in a 1073741823-byte rotating log. It made no ordinary indexed load and leaves the indexed refusal unchanged.
At P0x2f5c, B22477 within tag normalization has 6090 full records and 1821 classes. The exact native test at B22575 has no complete snapshot; its full class count is unavailable. The successor P0x2f64/B22581 has 6050 full records and 1800 classes. The earlier 2475 classes were measured at the native test of e423aa906b, so these instruction-specific counts are recorded separately.
The captured hotspot is P0x2f6c, the native zero-pair stack store: B22685..B22693 each have 4991 captured visits. B22685 and B22688 have no complete state snapshot, so the hotspot's full class count is unavailable. B22715 is a different native instruction, P0x3958, with 606 full records and 208 classes. Numeric reference IDs are normalized in each class count by the predecessor's method.
Slots 3,4,5,26 have native words -264,-256,-248,-80 and future reads at P0x4f58,P0x4df8,P0x3724 and P0x5040 respectively; preserve their tags and saved representatives. Full lifetime evidence is in live-saved-representatives.json.

The measured change resolves constant logical tag indices directly to their existing physical word and nibble, preserving siblings, the dynamic-index helper and native bytes. No runtime check is added. Independent-array checks pass 307200 constant-index updates over 512 capacities and 13 tag values, and BPF compilation passes. The separate dynamic-index layout check passes 307200 updates and BPF compilation. Generation runs within 6 GiB; guest loads run outside that limit. The load pipeline compares B using bsame.py and obeys vindex claim results before any load.
Raw evidence and scripts: /workspaces/kprog-raw/agenerr114/. Diagnostic source cd39481673375fe5d4c8047ef1e0b90e2ca05a98; candidate verification source {x.get('verify_commit')}.
Next: {next_step}
Blockers: {'none' if x['status'] in ('accepted','refused') else x['status']}. Background jobs: none after this pipeline completes.
'''
(R / 'README.md').write_text(text)
(R / 'result.md').write_text(text)
dst = M / 'kprog/results/verify-tasks/agenerr114'
dst.mkdir(exist_ok=True)
names = ['README.md', 'result.md', 'records.json', 'artifact-identity.json',
         'restored-commits.json', 'entry-classes.json', 'full-record-locations.json',
         'instruction-evidence.json', 'source-map-check.json', 'first-refusal-map.json',
         'live-saved-representatives.json', 'check_tag_layout.py', 'analyze_entries.py',
         'locate_full.py', 'finalize.py']
for n in names:
    shutil.copy2(R / n, dst / n)
shutil.copy2(R / 'diagnostic/identity.json', dst / 'diagnostic-identity.json')
shutil.copy2(R / 'diagnostic/histogram.json', dst / 'diagnostic-histogram.json')
result = C / 'cx/agenerr114/result.md'
result.write_text(text)
(R / 'receipt-message.txt').write_text('Record arm64 Tracee tag-normalization capture and constant-index writes\n')
with (R / 'receipt-commit.log').open('w') as out:
    subprocess.run([str(C / 'csub/commit.sh'), 'agenerr114', str(R / 'receipt-message.txt'),
                    *[str(p.relative_to(M)) for p in sorted(dst.iterdir()) if p.is_file()]], cwd=M, stdout=out,
                   stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, check=True)
receipt = subprocess.check_output(['git', 'log', '-1', '--format=%H', '--',
                                   'kprog/results/verify-tasks/agenerr114'], cwd=M, text=True).strip()
(R / 'receipt-commit.txt').write_text(receipt + '\n')
result.write_text(text + '\nReceipt commit ' + receipt + '\n')
(R / 'finalize.done').write_text('complete\n')
print('finalized', x['status'], action, receipt, flush=True)
