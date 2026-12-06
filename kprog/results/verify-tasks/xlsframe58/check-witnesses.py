"""Independently replay every retained store-to-read witness in source order."""
import gzip
import json
from pathlib import Path

raw = Path('/workspaces/kprog-raw/xlsframe58')
source = json.loads(Path('/var/tmp/kprog-tmp/xlsframe51/ir.json').read_text())
blocks = {None if k == 'null' else int(k): v for k, v in source['blocks'].items()}
evidence = json.loads(gzip.open(raw/'paired-evidence.json.gz', 'rt').read())
payload_events, tag_events = {}, {}
# The certified store tables are independently matched to the source text.
for read in evidence['reads']:
    for pair in read['pairs']:
        p, t = tuple(pair['payload_store']), tuple(pair['tag_store'])
        assert blocks[p[0]][p[1]].startswith('store volatile ptr '+pair['payload']+', ptr %1004,')
        assert blocks[t[0]][t[1]].startswith(('store i64 '+pair['tag_value']+', ptr %995,', 'store volatile i64 '+pair['tag_value']+', ptr %995,'))
        payload_events[p] = True
        tag_events[t] = True
checks = 0
for read in evidence['reads']:
    limit = next(i for i, line in enumerate(blocks[read['block']]) if line.startswith(read['observed_tag'][4]+' ='))
    for pair in read['pairs']:
        p = t = None
        path = pair['store_to_read_witness']
        for at, block in enumerate(path):
            end = limit if at == len(path)-1 else len(blocks[block])
            for i, line in enumerate(blocks[block][:end]):
                if line.startswith('store volatile ptr ') and ', ptr %1004,' in line:
                    p = block, i
                if (block, i) in tag_events:
                    t = block, i
        assert p == tuple(pair['payload_store'])
        assert t == tuple(pair['tag_store'])
        checks += 1
result = dict(request='post-LSEu4v', paired_witnesses_checked=checks, failed=0,
              limitation='Payload writes replayed directly; changing-tag stores replayed from the union of certified pair tables. Scalar branch feasibility remains open.')
(raw/'witness-checks.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result))
