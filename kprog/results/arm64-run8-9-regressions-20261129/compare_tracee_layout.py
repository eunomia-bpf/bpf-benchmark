"""Bind selected old/new native task-field reads to the actual ARM kernel layout."""
from pathlib import Path
import datetime
import json
import os
import re
import subprocess

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
KERNEL = Path('/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux')


def add_immediate(entry, offset):
    word = int.from_bytes(bytes.fromhex(entry['text_hex'])[offset:offset+4], 'little')
    if word & 0xff000000 != 0x91000000:
        raise RuntimeError(('Expected AArch64 ADD immediate', hex(offset), hex(word)))
    return dict(word=hex(word), rd=word & 31, rn=(word >> 5) & 31,
                immediate=((word >> 10) & 4095) << (12 if word & (1 << 22) else 0))


def main():
    os.sched_setaffinity(0, {16, 18})
    destination = OUT / 'tracee-layout-review.json'
    if destination.exists():
        raise RuntimeError('Output already exists: ' + str(destination))
    objects = json.loads((OUT / 'tracee-objects-review.json').read_text())['objects']
    command = ['pahole', '-C', 'task_struct', str(KERNEL)]
    result = subprocess.run(command, text=True, capture_output=True)
    (OUT / 'tracee-task-struct.stdout').write_text(result.stdout)
    (OUT / 'tracee-task-struct.stderr').write_text(result.stderr)
    result.check_returncode()
    reads = []
    for field, offset in [('group_leader', 0x188), ('real_parent', 0x1a4),
                          ('group_leader', 0x1b8), ('pid', 0x1cc), ('thread_pid', 0x1e4)]:
        matches = re.findall(r'\b' + field + r';\s*/\*\s*(\d+)\s', result.stdout)
        if len(matches) != 1:
            raise RuntimeError(('Ambiguous kernel field', field, matches))
        kernel_offset = int(matches[0])
        native = {run: add_immediate(obj['entries']['sys_exit_init'], offset)
                  for run, obj in objects.items()}
        reads.append(dict(field='task_struct.' + field, symbol='sys_exit_init',
                          symbol_byte_offset=offset, kernel_byte_offset=kernel_offset,
                          native=native,
                          matches_kernel={run: value['immediate'] == kernel_offset
                                          for run, value in native.items()}))
    source_path = 'kprog/x86/perf_context_lto.cpp'
    old_source = subprocess.check_output(['git', 'show', 'b993404db:' + source_path], cwd=ROOT, text=True)
    report = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                  kernel=str(KERNEL), command=command, returncode=result.returncode,
                  task_reads=reads,
                  source_context='vendor/repos/tracee/pkg/ebpf/c/common/context.h:init_task_context; common/task.h:get_leader_task/get_parent_task and pid helpers.',
                  old_compiler_source=dict(revision='b993404db', path=source_path,
                                           task_struct_mentioned='task_struct' in old_source),
                  scope='Decode static P address calculations and compare with the single ARM kernel. Source/assembly establishes incorrect old versus corrected current field offsets. It does not measure path frequency, selected tail targets, installed code or the causal share of the timing change.')
    destination.write_text(json.dumps(report, indent=2) + '\n')
    for row in reads:
        print(row['field'], {run: value['immediate'] for run, value in row['native'].items()},
              'kernel', row['kernel_byte_offset'])


if __name__ == '__main__':
    main()
