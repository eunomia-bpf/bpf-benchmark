"""Check arithmetic identities from the recorded native path-building code.
This models count/cursor transitions; it does not establish generator applicability.
"""
import json
from pathlib import Path

C, CAP, MASK = 4096, 127, (1 << 32) - 1
transitions = 0
classes = 0
for remaining in range(C + 1):
    # All n >= remaining take the same cap arm. Include UINT32 boundaries.
    names = list(range(remaining)) + sorted({remaining, min(remaining+1,MASK), (1<<31)-1, MASK})
    for name in names:
        # Native 9aa..9d1 / callback 2b22..2b3f.
        selected = min(name, remaining)
        slash = int(name < remaining)
        amount = selected + slash
        count = (remaining - amount) & MASK
        cursor = remaining - amount
        assert count == cursor and 0 <= count <= C
        # 9d8/9de and callback 2b4a/2b50 preserve this branch.
        assert amount <= remaining
        assert cursor < C or remaining == C and amount == 0
        transitions += 1
        classes += int(name >= remaining)

normal = []
for remaining in range(C+1):
    cursor = remaining
    used = C-remaining if remaining > 0 else 0
    kept = min(used, CAP)
    skip = max(used-CAP, 0)
    result = cursor+skip
    assert skip == used-kept
    assert result+kept <= C
    if used:
        assert result == C-kept
    if used >= 255:
        assert result == 3969 and kept == 127
    normal.append((remaining,used,result,kept))
# prepend_path no-progress output publishes used=0, original pointer remains.
for original in (C, C-10):
    used=kept=skip=0
    assert original+skip+kept <= C

# The current cap selector permits independent cursor and used values.
independent_cursor, independent_used = 4095, 4095
independent_result = independent_cursor + independent_used - min(independent_used,CAP)
assert independent_result == 8063
assert 1 + independent_used - min(independent_used,CAP) == 3969

summary = {
    'model': 'count/cursor arithmetic only; native CFG applicability needs compiler representation',
    'buffer_size': C, 'map_value_size': 4352, 'cap': CAP,
    'transitions_checked': transitions, 'large_name_representatives': classes,
    'remaining_states_checked': len(normal),
    'invariant': 'cursor_offset == remaining before output length publication',
    'positive_remaining_output': 'used=4096-remaining; cursor_offset+used=4096',
    'capped_output': 'cursor_after+kept=4096 when used>0; otherwise <=4096',
    'refused_path_used_interval': [255,4095],
    'refused_path_mathematical_cursor_after': 3969,
    'independent_domain_witness': {'cursor':4095,'used':4095,'kept':127,'result':independent_result},
    'generator_change': False, 'new_verifier_loads': 0,
}
Path(__file__).with_name('relation-check.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary))
