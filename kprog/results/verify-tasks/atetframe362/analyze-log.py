from pathlib import Path
import gzip, re, json, collections, bisect
R = Path('/workspaces/kprog-raw/atetframe362')
v = json.loads(Path('/workspaces/kprog-raw/atetframe360/load-results.json').read_text())[0]
rows = json.loads((R / 'source-map.json').read_text())
keys = [r['B'] for r in rows]

def loc(n):
    r = rows[max(0, bisect.bisect_right(keys, n) - 1)]
    previous = next((q for q in reversed(rows[:bisect.bisect_right(keys,n)]) if q['P'] is not None), None)
    return dict(B=n, P=r['P'], nearest_generated_P=previous['P'] if previous else None, source_line_matches=r['source_line_matches'], line=r['line'])
counts = collections.Counter()
safe = collections.Counter()
processed = None
jumps = None
last = None
endpoint = None
message = None
with gzip.open(v['log'], 'rt', errors='replace') as f:
    for line in f:
        m = re.match('^from (\\d+) to (\\d+):', line)
        if m:
            pair = (int(m[1]), int(m[2]))
            counts[pair] += 1
            if 'safe' in line:
                safe[pair] += 1
        m = re.match('^(\\d+): \\(', line)
        if m:
            last = int(m[1])
        m = re.search('processed (\\d+) insns', line)
        if m:
            processed = int(m[1])
        m = re.search('(\\d+) jumps is too complex', line)
        if m:
            jumps = int(m[1])
            endpoint = last
            message = line.strip()
        if 'too large' in line or 'invalid' in line or 'unbounded' in line:
            if endpoint is None:
                endpoint = last
                message = line.strip()
summary = dict(request='post-JJoagQ', source_commit=v['source_commit'], verify_commit=v['verify_commit'], verdict=v['status'], processed=processed, jumps=jumps, first_endpoint=loc(endpoint) if endpoint is not None else None, message=message, logged_resumptions=sum(counts.values()), top_resumed=[dict(source=loc(a), target=loc(b), resumes=c, safe=safe[a, b]) for (a, b), c in counts.most_common(12)], scope='Existing first-load log; resumption counts are logged events, not peak pending depth.')
(R / 'instruction-evidence.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps({k: summary[k] for k in ['verdict', 'processed', 'jumps', 'first_endpoint']}))

branches = collections.Counter()
with gzip.open(v['log'], 'rt', errors='replace') as f:
    for line in f:
        m = re.match(r'^(\d+): .*goto pc(-\d+)', line)
        if m:
            a = int(m[1]); b = a + 1 + int(m[2])
            branches[a, b] += 1
heads = [dict(branch=loc(a), target=loc(b), visits=c)
         for (a, b), c in branches.most_common(12)]
(R / 'candidate-loop-heads.json').write_text(json.dumps(heads, indent=2) + '\n')
