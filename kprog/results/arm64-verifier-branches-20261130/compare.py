"""Compare current B generation with captured B, without verifier execution."""
import argparse
import importlib.util
import io
import json
from pathlib import Path
import re
import tarfile

from elftools.elf.elffile import ELFFile

ROOT = Path('/workspaces/repository')
CAPTURE = ROOT / 'kprog/results/arm64-checked-corpus-20261127/guest-20261127T181144Z'


def executable_sections(data):
    elf = ELFFile(io.BytesIO(data))
    return {section.name: section.data() for section in elf.iter_sections()
            if section['sh_flags'] & 4}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    args = parser.parse_args()
    outcomes = json.loads((args.input / 'outcomes.json').read_text())
    if {r['request_id'] for r in outcomes} != {4, 13} or any(r['status'] != 'generated' for r in outcomes):
        raise ValueError('Both current generations must have completed; retain failures separately')
    current = {r['request_id']: r for r in outcomes}
    spec = importlib.util.spec_from_file_location('archived_service_reader',
        ROOT / 'kprog/results/verified-load-failures-20261129/review.py')
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    raw = reader.outer_files(CAPTURE)
    services = [data for name, data in raw.items() if name.endswith('/service.tar.gz')]
    if len(services) != 1:
        raise ValueError('Expected one archived service')
    rows = []
    with tarfile.open(fileobj=io.BytesIO(services[0]), mode='r|gz') as service:
        for member in service:
            match = re.search(r'/requests/(4|13)\.(?:success|failure)\.tar\.gz$', member.name)
            if not match:
                continue
            request_id = int(match[1])
            row = current[request_id]
            with tarfile.open(fileobj=io.BytesIO(service.extractfile(member).read())) as request:
                old_b = request.extractfile('request/generated/trusted_arm64.bpf.o').read()
                old_p = request.extractfile('request/kernel.native.o').read()
                old_c = request.extractfile('request/generated/trusted_arm64.bpf.c').read()
                metadata = json.load(request.extractfile('request/generation.metadata.json'))
                old_commands = [json.loads(line)['command'] for line in request.extractfile(
                    'request/generated/commands.jsonl').read().decode().splitlines()]
            artifacts = row['artifacts']
            current_commands = [json.loads(line)['command'] for line in
                (Path(artifacts['simulator_object']).parent / 'commands.jsonl').read_text().splitlines()]
            new_b = Path(artifacts['simulator_object']).read_bytes()
            old_sections, new_sections = executable_sections(old_b), executable_sections(new_b)
            sections = []
            for name in sorted(set(old_sections) | set(new_sections)):
                before, after = old_sections.get(name), new_sections.get(name)
                first = None
                if before is not None and after is not None and before != after:
                    first = next((i for i, pair in enumerate(zip(before, after)) if pair[0] != pair[1]),
                                 min(len(before), len(after)))
                sections.append(dict(section=name, old_instructions=None if before is None else len(before)//8,
                                     current_instructions=None if after is None else len(after)//8,
                                     identical=before == after, first_different_byte=first))
            replay_metadata = json.loads((args.input / str(request_id) / 'input-metadata.json').read_text())
            target_btf = replay_metadata.pop('kernel_btf')
            record = dict(request_id=request_id, symbol=row['symbol'], input_p_unchanged=
                          Path(artifacts['native_object']).read_bytes() == old_p,
                          input_map_metadata_unchanged=replay_metadata == metadata,
                          target_btf=target_btf, generated_c_unchanged=
                          Path(artifacts['simulator_source']).read_bytes() == old_c,
                          executable_sections=sections, all_executable_sections_unchanged=
                          old_sections == new_sections,
                          captured_commands=old_commands, current_commands=current_commands,
                          qualification='Executable equality is not full verifier-input identity: BTF, relocations, running kernel and live maps still matter; no acceptance claim')
            rows.append(record)
    if {r['request_id'] for r in rows} != {4, 13}:
        raise ValueError('Missing captured comparison')
    (args.input / 'comparison.json').write_text(json.dumps(rows, indent=2)+'\n')
    for row in rows:
        print(json.dumps(row), flush=True)


if __name__ == '__main__':
    main()
