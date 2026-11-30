"""Map the two retained ARM branch-limit refusals to their original B inputs.

No recompilation, native execution, kernel edits or verifier-limit changes.
Captured ELF objects stay in memory; llvm-objdump reads inherited memory FDs.
"""
import argparse
import collections
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import tarfile

from elftools.elf.elffile import ELFFile

ROOT = Path('/workspaces/repository')
CAPTURE = ROOT / 'kprog/results/arm64-checked-corpus-20261127/guest-20261127T181144Z'
TRACE = re.compile(r'^(\d+): \(([0-9a-f]{2})\) (.*)$')


def map_site(obj, source, program, pc, opcode, output):
    elf = ELFFile(io.BytesIO(obj))
    symbols = elf.get_section_by_name('.symtab')
    matches = [s for s in symbols.iter_symbols() if s.name == program and s['st_size']]
    if len(matches) != 1:
        raise ValueError(('Selected B entry is not unique', program))
    symbol = matches[0]
    section = elf.get_section(symbol['st_shndx'])
    offset = symbol['st_value'] + pc * 8
    instruction = struct.unpack_from('<BBhi', section.data(), offset)
    if instruction[0] != opcode:
        raise ValueError(('Verifier/ELF PC opcode mismatch', pc, opcode, instruction))
    fd = os.memfd_create('captured-bpf-object')
    try:
        with os.fdopen(os.dup(fd), 'wb') as stream:
            stream.write(obj)
        command = ['llvm-objdump-18', '--disassemble', '--line-numbers', f'/proc/self/fd/{fd}']
        with output.open('wb') as stream:
            subprocess.run(command, pass_fds=(fd,), stdout=stream, stderr=subprocess.PIPE,
                           check=True)
    finally:
        os.close(fd)
    lines = output.read_text().splitlines()
    selected, location = False, None
    for index, line in enumerate(lines):
        header = re.match(r'Disassembly of section (.*):', line)
        if header:
            selected = header[1] == section.name
            location = None
        if not selected:
            continue
        match = re.search(r'([^\s;]+\.(?:c|h|i)):(\d+)', line)
        if match:
            location = dict(path=match[1], line=int(match[2]))
        address = re.match(r'\s*(\d+):\s', line)
        if address and int(address[1]) == offset // 8:
            result = dict(section=section.name, entry=program, pc=pc,
                          opcode=opcode, instruction=list(instruction), location=location,
                          disassembly_excerpt=lines[max(0, index-12):index+5])
            if location and Path(location['path']).name == 'trusted_arm64.bpf.c':
                source_lines = source.splitlines()
                number = location['line']
                result['generated_c_excerpt'] = [dict(line=i+1, text=source_lines[i])
                    for i in range(max(0, number-6), min(len(source_lines), number+5))]
                native = [line for line in source_lines[:number]
                          if re.search(r'/\* 0x[0-9a-f]+:', line)]
                result['preceding_native_instruction'] = native[-1] if native else None
            return result
    raise ValueError(('No selected-section disassembly PC', section.name, pc))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    outcome = json.loads((CAPTURE / 'tetragon-outcome.json').read_text())
    wanted = {r['request_id']: r for r in outcome['requests']
              if 'The sequence of 8193 jumps is too complex.' in r.get('verifier_log', '')}
    if set(wanted) != {4, 13}:
        raise ValueError(('Captured diagnostic population changed', list(wanted)))
    spec = importlib.util.spec_from_file_location('archived_service_reader',
        ROOT / 'kprog/results/verified-load-failures-20261129/review.py')
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    raw = reader.outer_files(CAPTURE)
    services = [(name, data) for name, data in raw.items() if name.endswith('/service.tar.gz')]
    if len(services) != 1:
        raise ValueError('Expected one captured service archive')
    source_name, data = services[0]
    found = []
    with tarfile.open(fileobj=io.BytesIO(data), mode='r|gz') as service:
        for member in service:
            match = re.search(r'/requests/(\d+)\.(?:success|failure)\.tar\.gz$', member.name)
            if not match or int(match[1]) not in wanted:
                continue
            request_id = int(match[1])
            record = wanted[request_id]
            log = record['verifier_log']
            trace = [TRACE.match(line) for line in log.splitlines()]
            trace = [match for match in trace if match]
            final = trace[-1]
            pcs = collections.Counter(int(match[1]) for match in trace)
            with tarfile.open(fileobj=io.BytesIO(service.extractfile(member).read())) as request:
                obj = request.extractfile('request/generated/trusted_arm64.bpf.o').read()
                source = request.extractfile('request/generated/trusted_arm64.bpf.c').read().decode()
                artifacts = json.load(request.extractfile('request/generated/artifacts.json'))
            target = map_site(obj, source, artifacts['simulator_program'], int(final[1]),
                              int(final[2], 16), args.output / f'{request_id}.bpf.asm')
            counts = re.findall(r'processed (\d+) insns', log)
            row = dict(request_id=request_id, symbol=record['symbol'],
                       capture=str(CAPTURE.relative_to(ROOT)), outer_member=source_name,
                       request_member=member.name, processed=int(counts[-1]),
                       retained_log_bytes=len(log.encode()), retained_instruction_lines=len(trace),
                       observed_unique_pcs=len(pcs), most_observed_pcs=pcs.most_common(12),
                       final_verifier_instruction=final[0], verifier_tail=log.splitlines()[-18:],
                       mapped_site=target)
            (args.output / f'{request_id}.json').write_text(json.dumps(row, indent=2)+'\n')
            found.append(row)
            print(json.dumps(dict(request_id=request_id, symbol=record['symbol'],
                                  processed=row['processed'], mapped_site=target)), flush=True)
    if {r['request_id'] for r in found} != set(wanted):
        raise ValueError('A captured refusal request is missing')
    report = dict(scope='Offline captured-B diagnostic only; no acceptance or performance claim',
                  kernel_source='vendor/linux-framework/kernel/bpf/verifier.c:2100-2150',
                  limit_meaning='push_stack pending verifier-state list size, not total instruction count or linear branch count',
                  cases=found)
    (args.output / 'report.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
