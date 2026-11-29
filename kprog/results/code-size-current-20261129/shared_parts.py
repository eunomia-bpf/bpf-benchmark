"""Apply the existing disjoint-parts method to old/new captured kernel bodies."""
from pathlib import Path
import json
import os
import struct
import subprocess
import sys
import measure
from compare_selects import CAPTURE, KEY, ROOT, SYMBOL

HERE = Path(__file__).resolve().parent
WORK = Path('/var/tmp/kprog-tmp/perf/code-size-lpm-test')


def main():
    os.sched_setaffinity(0, {16, 18})
    stage, = sys.argv[1:]
    test = json.loads((HERE / 'lpm-test-v2-code.json').read_text())
    expected = bytes.fromhex(test['kernel_body_hex'])
    plan_path, = CAPTURE.glob(KEY + '.*link-plan.json')
    plan = json.loads(plan_path.read_text())
    output = WORK / 'linked.bin'
    relocs = WORK / 'linked.relocs.bin'
    patches = WORK / 'linked.map-patches.tsv'
    abi = WORK / 'linked.abi.tsv'
    command = [str(ROOT / 'kprog/x86/native_lab/native_link/target/release/native-link'),
        '--input', str(WORK / 'native.proof.o'), '--symbol', SYMBOL, '--mode', 'kernel',
        '--link-plan', str(plan_path), '--output', str(output), '--output-relocs', str(relocs),
        '--output-map-patches', str(patches), '--output-abi', str(abi)]
    run = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    (HERE / (stage + '-link.stdout')).write_bytes(run.stdout)
    (HERE / (stage + '-link.stderr')).write_bytes(run.stderr)
    run.check_returncode()
    if output.read_bytes() != expected:
        raise ValueError('CLI kernel bytes differ from the passed captured-program regression')
    folder = HERE / stage
    folder.mkdir(exist_ok=False)
    result = dict(command=command, returncode=run.returncode,
        test_source='lpm-test-v2-code.json', cli_bytes_equal_test=True,
        abi=abi.read_text(), map_patches=patches.read_text(), bodies={})
    for label, path, relocation_path, shared in [
        ('before', CAPTURE / (KEY + '.blob.bin'), CAPTURE / (KEY + '.relocs.bin'), []),
        ('after', output, relocs, [dict(start=test['shared_target'], end=len(expected),
                                      name='__native_link_typed_lpm_lookup_1')]),
    ]:
        code = measure.parts.decode(path, folder, label)
        code.update(payload_start=0, native_relocations=[dict(offset=offset, kind=kind, target=target)
            for offset, kind, target in struct.iter_unpack('<IIQ', relocation_path.read_bytes())])
        account = measure.parts.account(code, plan, True, (0, path.stat().st_size), shared)
        result['bodies'][label] = account
        print(label, account['total'], account['parts'])
    categories = set(result['bodies']['before']['parts']) | set(result['bodies']['after']['parts'])
    result['after_minus_before'] = {k: result['bodies']['after']['parts'].get(k, 0)
                                   - result['bodies']['before']['parts'].get(k, 0) for k in sorted(categories)}
    result['new_relocations'] = [dict(offset=o, kind=k, target=t)
                                for o, k, t in struct.iter_unpack('<IIQ', relocs.read_bytes())]
    result['limits'] = ['Same code-size-parts-20261129 disjoint categories/current tail matching.',
        'These are complete linked kernel bodies, excluding the installed kernel entry/exit wrapper on both sides.',
        'The shared last-function region includes its own ABI and map-address materialization.',
        'Raw bytes match the passing test. No program is loaded; current installed sizes and workload results stay unchanged.']
    (HERE / (stage + '.json')).write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
