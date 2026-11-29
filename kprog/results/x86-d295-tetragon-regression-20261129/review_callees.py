"""Compare all retained 4ac Tetragon cache entries with late d295 entries."""
from pathlib import Path
from elftools.elf.elffile import ELFFile
import datetime
import hashlib
import io
import json
import os
import re
import struct
import subprocess
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NEW = HERE/'late-d295-hot/capture'


def entry(raw):
    elf = ELFFile(io.BytesIO(raw))
    return sorted(s.name for s in elf.get_section_by_name('.symtab').iter_symbols()
                  if s['st_info']['type'] == 'STT_FUNC' and s['st_value'] == 0
                  and s['st_info']['bind'] in ['STB_GLOBAL', 'STB_WEAK'])


def symbols(raw):
    return {int(words[0], 16): words[2] for line in raw.decode().splitlines()
            if len(words := line.split()) >= 3}


def old_capture():
    listing = ROOT/'kprog/results/native-local-data-20261128/retry-closed/archive-files.txt'
    run = next(Path(s).parts[2] for s in listing.read_text().splitlines()
               if s.endswith('/details/apps/tetragon__observer.json'))
    prefix = 'kprog/results/core-header-route-20261128/x86-check-usage-retry/observations/'+run+'/post_rejit-start/'
    parts = sorted(listing.parent.glob('check.tar.zst.part-*'))
    cache = {}
    syms = None
    cat = subprocess.Popen(['cat', *map(str, parts)], stdout=subprocess.PIPE)
    with (HERE/'callee-old-archive.stderr').open('xb') as err:
        decoder = subprocess.Popen(['zstd', '-dc'], stdin=cat.stdout, stdout=subprocess.PIPE, stderr=err)
        cat.stdout.close()
        with tarfile.open(fileobj=decoder.stdout, mode='r|') as archive:
            for item in archive:
                if not item.isfile() or not item.name.startswith(prefix):
                    continue
                name = item.name[len(prefix):]
                if name == 'kallsyms.txt':
                    syms = symbols(archive.extractfile(item).read())
                match = re.fullmatch(r'linkcache/([^/]+)/([0-9a-f]{16})\.(proof\.o|blob\.bin|relocs\.bin|map-patches\.tsv|.*link-plan\.json)', name)
                if match:
                    cid, key, kind = match.groups()
                    cache.setdefault((cid, key), {})['plan' if kind.endswith('link-plan.json') else kind] = archive.extractfile(item).read()
        decoder.stdout.close()
        codes = [cat.wait(), decoder.wait()]
    assert not any(codes) and syms is not None, codes
    return cache, syms, dict(parts=list(map(str, parts)), prefix=prefix)


def summarize(key, files, syms):
    plan = json.loads(files['plan'])
    blob = files['blob.bin']
    normalized = bytearray(blob)
    base = next((x['percpu_base_addr'] for x in plan['lookup_maps'] if x['percpu_base_addr']), None)
    bindings = []
    if base is not None:
        for delta in [0, -16]:
            assert syms[base+delta] in ['this_cpu_off', 'current_task']
            needle = struct.pack('<I', (base+delta) & 0xffffffff)
            offsets = [i for i in range(len(blob)-3) if blob[i:i+4] == needle]
            for i in offsets:
                normalized[i:i+4] = struct.pack('<I', 0x70000000+delta)
            bindings.append(dict(symbol=syms[base+delta], address=base+delta, offsets=offsets))
    calls = [dict(offset=off, kind=kind, target=target, symbol=syms[target] if kind == 1 else None)
             for off, kind, target in struct.iter_unpack('<IIQ', files['relocs.bin'])]
    return dict(key=list(key), entries=entry(files['proof.o']), blob_bytes=len(blob),
        raw_sha256=hashlib.sha256(blob).hexdigest(), normalized_sha256=hashlib.sha256(normalized).hexdigest(),
        bindings=bindings, calls=calls, patches=files['map-patches.tsv'].decode().splitlines(), plan=plan)


def main():
    os.sched_setaffinity(0, {16, 18})
    old_files, old_syms, provenance = old_capture()
    old = [summarize(k, v, old_syms) for k,v in old_files.items() if 'proof.o' in v and 'blob.bin' in v]
    new = []
    syms = symbols((NEW/'kallsyms.txt').read_bytes())
    for proof in sorted(NEW.glob('cache/*/*.proof.o')):
        key = proof.name.split('.')[0]
        files = {kind:proof.with_name(key+'.'+kind).read_bytes()
                 for kind in ['proof.o', 'blob.bin', 'relocs.bin', 'map-patches.tsv']}
        plans = list(proof.parent.glob(key+'.*link-plan.json'))
        assert len(plans) == 1, plans
        files['plan'] = plans[0].read_bytes()
        new.append(summarize((proof.parent.name, key), files, syms))
    compared = []
    for a in old:
        candidates = [b for b in new if b['entries'] == a['entries']]
        for b in candidates:
            strip = lambda r:[{k:v for k,v in x.items() if k != 'target'} for x in r['calls']]
            compared.append(dict(entries=a['entries'], before=a['key'], after=b['key'],
                bytes=[a['blob_bytes'],b['blob_bytes']],
                symbol_rebound_bytes_equal=a['normalized_sha256'] == b['normalized_sha256'],
                resolved_call_names_and_offsets_equal=strip(a) == strip(b),
                map_patch_names_and_offsets_equal=a['patches'] == b['patches'],
                constants_equal=a['plan']['const_values'] == b['plan']['const_values']))
    result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        before=old, after=new, comparisons=compared, old_provenance=provenance,
        missing_current_entries=[r['entries'] for r in old if not any(r['entries']==b['entries'] for b in new)],
        scope='All available retained old4ac functional startup entries versus late d295 functional entries; not timed-run bindings. Every same-entry pairing retained, including multiple bindings. Explicit symbol operands and call names compared; equal code does not assert map contents or workload equality.')
    with (HERE/'callee-review.json').open('x') as stream:
        stream.write(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(before=len(old), after=len(new), pairs=len(compared),
        changed=[r for r in compared if not all(r[k] for k in ['symbol_rebound_bytes_equal','resolved_call_names_and_offsets_equal','map_patch_names_and_offsets_equal','constants_equal'])],
        missing=result['missing_current_entries'])))


if __name__ == '__main__':
    main()
