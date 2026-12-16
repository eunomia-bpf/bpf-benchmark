"""Detect lost high-half tags, word-boundary aliasing and invalidation errors."""
import pathlib
import re
import subprocess
import sys
import pytest
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'arm64/micro-prog'))
from arm64_tag_layout import live_tag_word_definitions


@pytest.mark.parametrize('capacity,indexes,expected_bytes', [
    (64, set(range(8)), 8),
    (288, {2, 4, 5, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 26}, 16),
    (288, {4, 5, 9, 22, 24}, 8),
    (288, set(), 8),
    (512, set(range(16)), 8),
    (512, set(range(17)), 16),
    (512, set(range(64)), 32),
])
def test_packed_tags_keep_every_live_nibble_and_full_word_invalidation(
        tmp_path, capacity, indexes, expected_bytes):
    definitions = live_tag_word_definitions(
        capacity, capacity, {index * 8 - capacity for index in indexes}, packed=True)
    expected = ' || '.join(f'((INDEX) == {i}U)' for i in sorted(indexes)) or '0'
    header = tmp_path / 'packed.h'
    header.write_text('\n'.join(definitions) + '\n#define EXPECTED_TAG_INDEX_PRESENT(INDEX) (' + expected + ')\n')
    binary = tmp_path / 'tag-contract'
    subprocess.run(['cc', '-O2', f'-DCAPACITY={capacity}',
                    '-DEXPECTED_WORD_BYTES=8', f'-DEXPECTED_TAG_STORAGE_BYTES={expected_bytes}',
                    '-include', str(header), '-I', str(ROOT),
                    str(ROOT / 'verify/arm64_tag_word_contract.c'), '-o', str(binary)],
                   check=True, capture_output=True)
    subprocess.run([str(binary)], check=True, capture_output=True)


def test_packed_tags_keep_complete_layout_for_unknown_reads():
    assert live_tag_word_definitions(288, 288, {None, -256}, packed=True) == []


def test_bpf_packed_updates_use_full_scalar_stores_and_inline_accessors(tmp_path):
    indexes = {2, 4, 5, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 26}
    definitions = live_tag_word_definitions(
        288, 288, {index * 8 - 288 for index in indexes}, packed=True)
    source = tmp_path / 'tag-storage.c'
    source.write_text('\n'.join(definitions) + r'''
typedef unsigned char __u8;
typedef unsigned int __u32;
typedef unsigned long long __u64;
typedef long long __s64;
typedef __u64 arm64_sim_tag_word __attribute__((may_alias));
#define ARM64_SIM_LOCAL_BPF_H
#define ARM64_SIM_ENABLE_STACK
#define __bpf__
#define ARM64_SIM_STACK_BYTES 288U
#define KPROG_ARM64_STACK_WORDS(N) (((N)+7U)/8U)
#define KPROG_ARM64_STACK_TAG_SLOTS(N) KPROG_ARM64_STACK_WORDS(N)
#define SEC(X)
#include "verifier_range_shaping.h"
int tag_storage(__u64 index, __u8 tag) {
 __u8 __a64_stack_tag[ARM64_SIM_TAG_STORAGE_BYTES(288U)] __attribute__((aligned(8)))={0};
 ARM64_SIM_L_TAG_SET(4U,2U);
 ARM64_SIM_L_TAG_SET(index,tag);
 ARM64_SIM_L_SCALAR_STACK_INVALIDATE();
 __u8 result; ARM64_SIM_L_TAG_GET_INTO(result,4U); return result;
}
''')
    output = tmp_path / 'tag-storage.ll'
    subprocess.run(['clang-18', '-O2', '-target', 'bpf', '-S', '-emit-llvm',
                    '-I', str(ROOT), str(source), '-o', str(output)],
                   check=True, capture_output=True)
    text = output.read_text()
    assert re.search(r'\bstore volatile i64\b', text)
    assert not re.search(r'\bstore volatile i(?:8|16|32)\b', text)
    assert len(re.findall(r'^define ', text, re.M)) == 1
