"""Read retained requests for the coordinator's 2026-11-30 00:41Z order."""
import argparse
import collections
import io
import json
from pathlib import Path
import re
import struct
import subprocess
import tarfile

from elftools.elf.elffile import ELFFile


def bpf_stack(data):
    """Measure emitted R10 accesses and explicit R10-relative addresses.

    This is per-frame emitted depth, not a verifier call-chain depth analysis.
    Include the copied frame-pointer plus immediate form used for helper args.
    """
    elf = ELFFile(io.BytesIO(data))
    if elf['e_machine'] != 'EM_BPF':
        raise ValueError('Expected a BPF object')
    deepest = 0
    instruction_count = 0
    for section in elf.iter_sections():
        if not section['sh_flags'] & 4:
            continue
        code = section.data()
        if len(code) % 8:
            raise ValueError('Unaligned BPF instruction section')
        instructions = list(struct.iter_unpack('<BBhi', code))
        instruction_count += len(instructions)
        for index, (opcode, regs, offset, immediate) in enumerate(instructions):
            dst, src = regs & 15, regs >> 4
            cls = opcode & 7
            if ((cls == 1 and src == 10) or (cls in (2, 3) and dst == 10)) and offset < 0:
                deepest = max(deepest, -offset)
            if opcode == 0xbf and src == 10 and index + 1 < len(instructions):
                op2, regs2, _, imm2 = instructions[index + 1]
                if regs2 & 15 == dst and op2 == 0x07 and imm2 < 0:
                    deepest = max(deepest, -imm2)
    return deepest, instruction_count


def request_row(data, source, request):
    logs, objects = {}, []
    arch, symbol, failure = None, None, None
    with tarfile.open(fileobj=io.BytesIO(data), mode='r|gz') as inner:
        for member in inner:
            if not member.isfile():
                continue
            name = member.name
            if name.endswith(('verify.stderr', 'simulator-failure.json', 'kernel.entry')):
                text = inner.extractfile(member).read().decode('utf-8', 'replace')
                if name.endswith('simulator-failure.json'):
                    failure = json.loads(text)
                elif name.endswith('kernel.entry'):
                    symbol = text.strip()
                else:
                    logs[name] = text
            elif name.endswith('kernel.native.o'):
                header = inner.extractfile(member).read(20)
                if header[:4] != b'\x7fELF':
                    raise ValueError('Native object is not ELF')
                machine = struct.unpack_from('<H', header, 18)[0]
                arch = {62: 'x86', 183: 'arm64'}[machine]
            elif name.endswith('.bpf.o'):
                # All request-local B objects are retained, including failed attempts.
                objects.append((name, inner.extractfile(member).read()))
    if failure is None:
        return None
    text = '\n'.join(logs.values()) + '\n' + str(failure.get('stderr', '')) + '\n' + str(failure.get('error', ''))
    counts = [int(x) for x in re.findall(r'processed\s+(\d+)\s+insns?', text, re.I)]
    offsets = [abs(int(x)) for x in re.findall(r'invalid (?:write|read) to stack R10 off=(-?\d+)', text)]
    complexity = 'too complex' in text.lower() or 'argument list too long' in text.lower() or 'E2BIG' in text or any(x > 1000000 for x in counts)
    stack = []
    for name, obj in objects:
        depth, insns = bpf_stack(obj)
        stack.append(dict(member=name, frame_depth=depth, emitted_instructions=insns))
    return dict(source=source, request=request, arch=arch, symbol=symbol,
                stage=failure.get('stage'), processed=max(counts, default=0),
                complexity_rejection=complexity, first_rejected_stack_depth=max(offsets, default=0),
                b_objects=stack, verifier_tail=text[-1800:])


def scan_service(stream, source, output):
    requests = rejected = 0
    with tarfile.open(fileobj=stream, mode='r|gz') as outer:
        for member in outer:
            if member.isfile() and '/requests/' in member.name and member.name.endswith('.tar.gz'):
                requests += 1
                row = request_row(outer.extractfile(member).read(), source, member.name)
                if row is not None:
                    rejected += 1
                    output.write(json.dumps(row) + '\n')
                    output.flush()
    return dict(source=source, requests=requests, rejected=rejected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--service', type=Path, action='append')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    roots = [Path('/workspaces/kprog-raw') / name for name in ('verified', 'perf', 'omp')]
    services = sorted(args.service or {p for root in roots for p in root.rglob('service.tar.gz')})
    inventory = []
    (args.output / 'inputs.json').write_text(json.dumps([dict(path=str(p), bytes=p.stat().st_size) for p in services], indent=2) + '\n')
    with (args.output / 'rejected.jsonl').open('w') as output:
        for path in services:
            print('READ', path, flush=True)
            with path.open('rb') as stream:
                inventory.append(scan_service(stream, str(path), output))
        if not args.service:
            # Root rebuilds archived some ARM captures into published multipart files.
            for folder in sorted(Path('kprog/results/arm64-checked-corpus-20261127').glob('guest-*')):
                controller = json.loads((folder / 'controller.json').read_text())
                if list(Path(controller['raw']).rglob('service.tar.gz')):
                    continue
                parts = sorted(folder.glob('evidence.tar.zst.part-*'))
                if not parts:
                    raise FileNotFoundError(folder)
                cat = subprocess.Popen(['cat', *map(str, parts)], stdout=subprocess.PIPE)
                decoder = subprocess.Popen(['zstd', '-dc'], stdin=cat.stdout, stdout=subprocess.PIPE)
                cat.stdout.close()
                with tarfile.open(fileobj=decoder.stdout, mode='r|') as archive:
                    for member in archive:
                        if member.isfile() and member.name.endswith('/service.tar.gz'):
                            source = str(folder) + ':' + member.name
                            print('READ', source, flush=True)
                            inventory.append(scan_service(archive.extractfile(member), source, output))
                decoder.stdout.close()
                statuses = [decoder.wait(), cat.wait()]
                if any(statuses):
                    raise RuntimeError(('Multipart reader failed', folder, statuses))
    rows = [json.loads(line) for line in (args.output / 'rejected.jsonl').read_text().splitlines()]
    summary = dict(archives=len(inventory), requests=sum(x['requests'] for x in inventory), rejected=len(rows), by_arch={})
    for arch in sorted({r['arch'] or 'unknown' for r in rows}):
        selected = [r for r in rows if (r['arch'] or 'unknown') == arch]
        limits = [r for r in selected if r['complexity_rejection']]
        frames = [(obj['frame_depth'], r['source'], r['request'], obj['member'], r['symbol']) for r in selected for obj in r['b_objects']]
        summary['by_arch'][arch] = dict(rejected=len(selected), stages=dict(collections.Counter(r['stage'] for r in selected)), complexity_rejections=len(limits), max_processed=max((r['processed'] for r in limits), default=0), max_rejected_offset=max((r['first_rejected_stack_depth'] for r in selected), default=0), largest_frames=sorted(frames, reverse=True)[:10])
    (args.output / 'inventory.json').write_text(json.dumps(inventory, indent=2) + '\n')
    (args.output / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    main()
