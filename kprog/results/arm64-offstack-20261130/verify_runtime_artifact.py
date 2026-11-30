"""Verify the exported ARM archive and copied root without running ARM code."""
from pathlib import Path
import hashlib
import json
import subprocess
import tarfile
import sys

HERE = Path(__file__).resolve().parent
RAW = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/workspaces/kprog-raw/perf/arm64-offstack-20261130/retry-0449/runtime')
record = json.loads((RAW / 'controller.json').read_text())
image = json.loads(subprocess.check_output(['docker', 'image', 'inspect',
    'bpf-benchmark/runner-runtime:arm64']))[0]
if image['Id'] != record['image']:
    raise RuntimeError('Current ARM image identity differs from controller')
root = Path('/workspaces/repository/.cache/qemu-arm64-root')
checked = []
for row in record['payloads']:
    source = Path(row['source'])
    target = root / row['path']
    a = hashlib.sha256(source.read_bytes()).hexdigest()
    b = hashlib.sha256(target.read_bytes()).hexdigest()
    if a != b:
        raise RuntimeError('Copied payload differs: ' + str(target))
    checked.append(dict(path=row['path'], sha256=b))
archive = Path(record['image_export']['canonical'])
h = hashlib.sha256()
with archive.open('rb') as stream:
    for block in iter(lambda: stream.read(1024 * 1024), b''):
        h.update(block)
if h.hexdigest() != record['image_export']['sha256']:
    raise RuntimeError('Export digest differs')
with tarfile.open(archive) as source:
    def blob(descriptor):
        algorithm, digest = descriptor['digest'].split(':')
        raw = source.extractfile('blobs/' + algorithm + '/' + digest).read()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise RuntimeError('OCI descriptor digest differs')
        return json.loads(raw)
    index = json.load(source.extractfile('index.json'))
    descriptor = next(d for d in index['manifests'] if d['digest'] == record['image'])
    image_index = blob(descriptor)
    platform = next(d for d in image_index['manifests']
                    if d['platform']['architecture'] == 'arm64' and d['platform']['os'] == 'linux')
    manifest = blob(platform)
    config = blob(manifest['config'])
    if config['architecture'] != 'arm64' or config['rootfs']['diff_ids'] != image['RootFS']['Layers']:
        raise RuntimeError('Archive architecture/layers differ from published image')
    result = dict(image=record['image'], export_sha256=h.hexdigest(),
        architecture=config['architecture'], os=config['os'],
        image_index=descriptor, platform_manifest=platform, config=manifest['config'],
        payload_count=len(checked), payloads=checked,
        initial_probe='An initial config-digest == image-ID comparison was inapplicable: this Docker store reports an OCI index ID. Verified the actual index -> ARM manifest -> config digest chain and rootfs instead.',
        scope='Archive identity/digests/architecture/layers and all copied root payload bytes verified. Spark KVM execution pending.')
output = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / 'runtime-artifact-verification.json'
output.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps({k:v for k,v in result.items() if k != 'payloads'}, indent=2))
