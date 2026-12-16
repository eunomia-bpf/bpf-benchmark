"""Place only tag groups observed by the native stack-read analysis."""


def live_tag_word_definitions(capacity, bias, reads, *, packed=False):
    if None in reads:
        return []
    slots = (capacity + 7) // 8
    extra = 2 + (slots + 7) // 8
    address = extra + (slots > 20)
    context = address + (slots > 4)
    link = context + (slots > 5)

    def group(index):
        if index == 24:
            return 0
        if index == 9:
            return 1
        if index == 4:
            return address
        if index == 5:
            return context
        if index == 22:
            return link
        return extra if index >> 2 == 5 else 2 + (index >> 3)

    indexes = {(offset + bias) // 8 for offset in reads
               if 0 <= offset + bias < capacity and (offset + bias) % 8 == 0}
    if packed:
        bindings = ' '.join(f'M({index}U, {rank // 16}U, {4 * (rank % 16)}U)'
                            for rank, index in enumerate(sorted(indexes)))
        return [f'#define ARM64_SIM_TAG_PACKED_WORDS {max(1, (len(indexes) + 15) // 16)}U',
                f'#define ARM64_SIM_TAG_PACKED_BINDINGS(M) {bindings}']
    groups = sorted({group(index) for index in indexes})
    present = ' || '.join(f'(__a64_tag_live_word == {word}ULL)' for word in groups) or '0'
    rank = ' + '.join(f'(__a64_tag_rank_word > {word}ULL)' for word in groups) or '0ULL'
    return [f'#define ARM64_SIM_TAG_LIVE_WORD_COUNT(CAPACITY) {max(1, len(groups))}U',
            f'#define ARM64_SIM_TAG_LIVE_WORD_PRESENT(WORD) ({{ __u64 __a64_tag_live_word=(WORD); {present}; }})',
            f'#define ARM64_SIM_TAG_LIVE_WORD_RANK(WORD) ({{ __u64 __a64_tag_rank_word=(WORD); {rank}; }})']
