"""Attribute retained Cilium startup records without changing or rerunning a guest."""
from pathlib import Path
import datetime
import json
import os
import re
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
PREVIOUS = ROOT / 'kprog/results/native-local-data-20261128'
STAMP = re.compile(r'^\[([\d.]+) pid=(\d+) tid=(\d+)\] (.*)$')
START = re.compile(r'BPF_PROG_LOAD type=(\d+) \(([^)]+)\) name=(.*?) insn_cnt=(\d+) hash=(\S+)')
END = re.compile(r'  PROG_LOAD -> fd=(-?\d+) errno=(\d+) kernel_prog_id=(\d+)')


def calls(text):
    pending, completed, replacements = {}, [], 0
    errors, error_block = [], None
    for number, line in enumerate(text.splitlines(), 1):
        stamp = STAMP.match(line)
        if not stamp:
            if error_block is None:
                raise ValueError(('Unrecognized shim line', number, line))
            error_block['continuation_lines'].append(dict(line=number, text=line))
            continue
        seconds, pid, tid, message = stamp.groups()
        seconds, pid, tid = float(seconds), int(pid), int(tid)
        key = pid, tid
        error_block = None
        if message.startswith('native-loader failed '):
            error_block = dict(line=number, seconds=seconds, pid=pid, tid=tid,
                               message=message, continuation_lines=[])
            errors.append(error_block)
        start = START.match(message)
        if start:
            if key in pending:
                raise ValueError(('Overlapping loads on one thread', key, number))
            typ, typ_name, name, count, original_hash = start.groups()
            pending[key] = dict(start_line=number, start_seconds=seconds, pid=pid,
                                tid=tid, program=name, prog_type=int(typ),
                                prog_type_name=typ_name, insn_count=int(count),
                                captured_bytecode_hash=original_hash)
        elif message.startswith('native-loader replaced '):
            record = pending[key]
            record.update(replacement_line=number, replacement_seconds=seconds)
            replacements += 1
        elif message.startswith('native-loader jit-info '):
            kind = message.split()[2]
            if kind in ('original', 'native'):
                pending[key][kind + '_info'] = dict(line=number, seconds=seconds,
                                                   message=message)
        else:
            end = END.match(message)
            if end:
                record = pending.pop(key)
                fd, errno, ident = map(int, end.groups())
                record.update(end_line=number, end_seconds=seconds,
                              inclusive_seconds=seconds-record['start_seconds'],
                              fd=fd, errno=errno, kernel_prog_id=ident)
                completed.append(record)
    return dict(completed=completed, unfinished=list(pending.values()),
                replacements=replacements, errors=errors)


def interval_union(intervals):
    merged = []
    for start, end in sorted(intervals):
        if end < start:
            raise ValueError(('Backward interval', start, end))
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(end, merged[-1][1])
        else:
            merged.append([start, end])
    return dict(intervals=merged, seconds=sum(b-a for a, b in merged))


def main():
    os.sched_setaffinity(0, {16, 18})
    source = PREVIOUS / 'arm-cilium-failure/raw-records.tar.gz'
    with tarfile.open(source) as archive:
        def member(suffix):
            matches = [m for m in archive.getmembers() if m.name.endswith(suffix)]
            if len(matches) != 1:
                raise ValueError(('Ambiguous archive member', suffix, matches))
            m = matches[0]
            return m.name, archive.extractfile(m).read().decode()
        native_member, native_text = member('cilium__agent.post_rejit.log')
        baseline_member, baseline_text = member('cilium__agent.baseline.log')
        app_member, app_text = member('cilium__agent.json')
    app = json.loads(app_text)
    native, baseline = calls(native_text), calls(baseline_text)
    expected = json.loads((PREVIOUS / 'arm-cilium-failure/evidence.json').read_text())
    if native['replacements'] != len(expected['native_installations']):
        raise ValueError('Replacement count differs from the published receipt')
    installed = [r for r in native['completed'] if 'replacement_seconds' in r]
    native['completed_replacement_union'] = interval_union(
        [(r['start_seconds'], r['end_seconds']) for r in installed])
    native['completed_replacement_elapsed_span_seconds'] = (
        max(r['end_seconds'] for r in installed)-min(r['start_seconds'] for r in installed))
    native['inclusive_duration_range_seconds'] = [
        min(r['inclusive_seconds'] for r in installed),
        max(r['inclusive_seconds'] for r in installed)]
    # These are application-reported BPF template compiles, not native LTO.
    templates, endpoint_events = [], {}
    for line in app['error'].splitlines():
        match = re.search(r'file-path=(\S+) BPFCompilationTime=([\d.]+)s', line)
        if match:
            templates.append(dict(file=match[1], seconds=float(match[2]), raw_line=line))
        for event in ('Create endpoint request', 'Waiting for endpoint to be generated',
                      'Reloaded endpoint BPF program', 'Creation of endpoint failed'):
            if f'msg="{event}"' in line:
                clock = re.search(r'time=1970-01-01T(\d+):(\d+):([\d.]+)Z', line)
                if not clock or event in endpoint_events:
                    raise ValueError(('Ambiguous application event', event, line))
                h, m, s = map(float, clock.groups())
                endpoint_events[event] = dict(wall_seconds=h*3600+m*60+s, raw_line=line)
    guest = ROOT / 'kprog/results/arm64-checked-corpus-20261127/guest-20261127T090610Z'
    controller = json.loads((guest / 'controller.json').read_text())
    outcome = json.loads((guest / 'startup-outcome.json').read_text())
    checked_attribution_file = guest.parent / 'loadtime-attribution.json'
    checked_attribution = json.loads(checked_attribution_file.read_text())
    profile_dir = ROOT / 'kprog/results/arm64-loadtime-20261127/profile-20261127T112230Z'
    profile = json.loads((profile_dir / 'controller.json').read_text())
    checked = dict(controller=str((guest / 'controller.json').relative_to(ROOT)),
                   source_revision=controller['revision'],
                   started_utc=controller['started_utc'], guest_command=controller['guest_command'],
                   startup_outcome=outcome,
                   historical_stage_attribution_source=str(checked_attribution_file.relative_to(ROOT)),
                   historical_stage_attribution=checked_attribution,
                   historical_frontend_profile=dict(
                       controller=str((profile_dir / 'controller.json').relative_to(ROOT)),
                       scope=profile['scope'], specimen=profile['specimen'],
                       commands=profile['commands'],
                       trace_totals=profile['trace_totals'],
                       frontend_byte_equal_original=profile['frontend_byte_equal_original'],
                       B_entire_object_equal_original=profile['B_entire_object_equal_original']))
    spark = []
    for run in range(5, 9):
        raw = Path(f'/workspaces/kprog-raw/arm64-spark-run{run}/spark-9773')
        for prefix in ('workspaces/repository', 'root/workspaces/repository'):
            for file in sorted((raw / prefix / 'corpus/results').glob('*/details/apps/cilium__agent.json')):
                data = json.loads(file.read_text())
                spark.append(dict(run=run, host='spark-9773', source=str(file),
                                  status=data['status'], error=data['error'],
                                  baseline_present=data['baseline'] is not None,
                                  post_present=data['post_rejit'] is not None))
    result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  source_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'],
                                                          cwd=ROOT, text=True).strip(),
                  scope='Existing records only; no production, image, flags or benchmark change.',
                  ordinary_tcg=dict(archive=str(source.relative_to(ROOT)),
                                    image=expected['image'], app_status=app['status'],
                                    app_error=app['error'], post_present=app['post_rejit'] is not None,
                                    native_member=native_member, baseline_member=baseline_member,
                                    app_member=app_member, native=native, baseline=baseline,
                                    application_bpf_template_compiles=templates,
                                    application_endpoint_events=endpoint_events,
                                    application_wait_to_reload_seconds=(
                                        endpoint_events['Reloaded endpoint BPF program']['wall_seconds']-
                                        endpoint_events['Waiting for endpoint to be generated']['wall_seconds'])),
                  historical_checked_tcg=checked, ordinary_spark_inventory=spark,
                  limits=[
                      'Shim times use CLOCK_MONOTONIC; app tail has wall timestamps. No cross-clock subtraction.',
                      'A captured load includes original verification/JIT, context/map resolution, native-link (which may wait for and run LTO), patching and upload/stub load.',
                      'Both original/native jit-info lines occur after replacement loading. Their difference does not measure native loading.',
                      'Completed-load union is occupied wall time, not summed CPU/compiler time; concurrent threads overlap.',
                      'Unfinished loads are retained separately; their unobserved end is not assigned a duration.',
                      'Ordinary C-entry discards LoadedProgram timings; even native_link_exec_ns would combine LTO wait/compile and linking.',
                      'The 900s controller here is explicitly x86 TCG, not a Spark run. Earlier Spark 900s provenance is not yet located.',
                      'Historical checked frontend profile predates the common decoder-const repair and is not current ordinary native LTO.',
                      'Current Spark run9 is coordinator-owned and has not been collected here; old completed runs cannot stand in for it.'])
    (HERE / 'review.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(dict(replacements=native['replacements'],
                          unfinished=native['unfinished'],
                          completed_union=native['completed_replacement_union'],
                          elapsed_span=native['completed_replacement_elapsed_span_seconds'],
                          inclusive_range=native['inclusive_duration_range_seconds'],
                          templates=templates, spark_cases=len(spark)), indent=2))


if __name__ == '__main__':
    main()
