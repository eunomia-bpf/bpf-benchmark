"""Check arithmetic identities used by the retained native instruction record."""
import json

MASK = (1 << 32) - 1
cases = 0
for remaining in range(4097):
    # Every length above 4096 takes the same unsigned comparison arm.
    lengths = list(range(4097)) + [4097, 65535, 65536, (1 << 31)-1, 1 << 31, MASK]
    for length in lengths:
        # P0x9b0..0x9cf and callback P0x2b27..0x2b3c.
        difference = (length - remaining) & MASK
        borrow = int(length < remaining)
        excess = 0 if borrow else difference
        clipped = length if length <= remaining else remaining
        debit = clipped + borrow
        following = (remaining - debit) & MASK
        assert debit == min(length, remaining) + int(length < remaining)
        assert 0 <= debit <= remaining
        assert 0 <= following <= remaining <= 4096
        # With cursor-base == remaining on entry, the native guard succeeds
        # exactly for a nonzero debit; a zero debit at 4096 leaves both intact.
        candidate_cursor = remaining - debit
        guard = candidate_cursor <= 4095
        if not guard:
            assert remaining == following == candidate_cursor == 4096 and debit == 0
        assert candidate_cursor == following
        cases += 1

qwords = 0
max_qword_offset = -1
for remaining in range(4097):
    count = 4096 - remaining if remaining else 0
    # P0xb75..0xb82; P0xccb adds skip to the retained cursor.
    skip = max(count - 127, 0)
    amount = min(count, 127)
    start = remaining + skip
    assert start + amount == (4096 if remaining else 0)
    if count >= 8:
        cursor = 0
        while True:
            assert 0 <= cursor and cursor + 8 <= amount
            assert 0 <= start + cursor <= 4088
            assert start + cursor + 8 <= 4096 <= 4352
            assert 25488 + cursor + 8 <= 25632
            max_qword_offset = max(max_qword_offset, start + cursor)
            qwords += 1
            prior = cursor
            cursor = prior + 8
            if prior + 16 > amount:
                break
    assert 25488 + amount <= 25632
print(json.dumps(dict(transition_cases=cases, final_copy_cases=4097,
                      qword_accesses=qwords, maximum_qword_offset=max_qword_offset,
                      width=8, logical_buffer_bytes=4096, map_value_bytes=4352,
                      verdict='arithmetic identities hold'), sort_keys=True))
