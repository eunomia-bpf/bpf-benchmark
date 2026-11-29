"""Retain representative raw call-chain records for the measured native hot paths."""
from pathlib import Path
import collections
import importlib.util
import json
import os
import re
import subprocess

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('retained_pmu_analysis', HERE / 'analyse.py')
analysis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analysis)


def main():
    os.sched_setaffinity(0, {16, 18})
    report = json.loads((HERE / 'pmu-analysis.json').read_text())
    low, high = report['windows']['post_rejit']['inferred_worker']
    off = (report['clock_offsets']['host_realtime_minus_monotonic'] -
           report['clock_offsets']['guest_realtime_minus_monotonic'])
    tables = {ph: analysis.kernel_table(analysis.OUT / 'observations' / ph / 'kallsyms.txt')
              for ph in ('baseline', 'post_rejit')}
    code = {ph: analysis.index(analysis.captured_code(ph)) for ph in tables}
    native = analysis.index(report['native_programs'])
    targets = {'core:resilient_queued_spin_lock_slowpath', 'core:asm_exc_page_fault',
               'core:bpf_ksym_find'}
    targets.update(row['label'] for row in report['native_programs']
                   if row['original']['tag'] == 'd9601a7cf35a5c65')
    pattern = re.compile(r'^\d+ (\d+) \S+ \[\S+\]: PERF_RECORD_SAMPLE\(IP, 0x([45])\): '
                         r'(\d+)/(\d+): 0x([0-9a-f]+) period: (\d+)')
    counts = collections.Counter()
    chain_sizes = collections.defaultdict(collections.Counter)
    frame_counts = collections.defaultdict(collections.Counter)
    examples = {}
    current = None

    def finish():
        if current is None:
            return
        label, lines = current
        counts[label] += 1
        match = re.search(r'(?:callchain|FP chain):\s*nr:\s*(\d+)', ''.join(lines))
        size = int(match[1]) if match else 'not printed'
        chain_sizes[label][str(size)] += 1
        frames = [line for line in lines if re.match(r'^\.{5}\s+\d+:\s+[0-9a-f]+', line)
                  and 'PERF_CONTEXT_' not in line]
        frame_counts[label][str(len(frames))] += 1
        if label not in examples:
            examples[label] = lines

    raw = Path(report['controller']['raw']) / 'host-perf.data'
    command = [analysis.PERF, 'report', '-D', '-i', str(raw)]
    with (HERE / 'chains-v2.stderr').open('x') as error:
        proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=error, text=True)
        for line in proc.stdout:
            if 'PERF_RECORD_SAMPLE(' in line:
                finish()
                current = None
                match = pattern.match(line)
                if match and low <= int(match[1]) / 1e9 + off < high:
                    guest_time = int(match[1]) / 1e9 + off
                    label, _ = analysis.resolve('post_rejit', int(match[5], 16), guest_time,
                                                tables, code, native)
                    if label in targets:
                        current = (label, [line])
            elif current is not None:
                current[1].append(line)
        finish()
        proc.stdout.close()
        code = proc.wait()
    if code:
        raise RuntimeError(('perf report failed', code))
    result = dict(command=command, returncode=code, window=[low, high],
        selected_sample_counts=dict(counts), callchain_lengths={k: dict(v) for k, v in chain_sizes.items()},
        non_context_frame_counts={k: dict(v) for k, v in frame_counts.items()},
        first_record_examples=examples,
        scope='All selected native-worker samples counted, first raw record retained per symbol. Unknown/host-context frames are not claimed to be guest BPF callers. No runtime or benchmark change.')
    with (HERE / 'callchain-records-v2.json').open('x') as stream:
        stream.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: result[k] for k in ('selected_sample_counts', 'callchain_lengths',
                                           'non_context_frame_counts')}))


if __name__ == '__main__':
    main()
