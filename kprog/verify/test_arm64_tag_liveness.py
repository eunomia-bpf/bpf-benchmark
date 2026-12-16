"""Detect lost sibling tags and physical aliasing after unused-group removal."""
import pathlib
import subprocess
import sys
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'arm64/micro-prog'))
from arm64_tag_layout import live_tag_word_definitions


@pytest.mark.parametrize('capacity,indexes,expected_bytes', [
    (64, set(range(8)), 12),
    (288, {2, 4, 5, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 26}, 32),
    (288, {9}, 4),
    (288, {4, 5}, 8),
    (288, {20, 21, 22, 24}, 12),
    (288, set(), 4),
])
def test_sparse_tag_groups_keep_live_nibbles_and_separate_saved_tags(
        tmp_path, capacity, indexes, expected_bytes):
    definitions = live_tag_word_definitions(
        capacity, capacity, {index * 8 - capacity for index in indexes})
    header = tmp_path / 'tag-layout.h'
    header.write_text('\n'.join(definitions) + '\n')
    binary = tmp_path / 'tag-contract'
    subprocess.run(['cc', '-O2', f'-DCAPACITY={capacity}',
                    '-DEXPECTED_WORD_BYTES=4', f'-DEXPECTED_TAG_STORAGE_BYTES={expected_bytes}',
                    '-include', str(header), '-I', str(ROOT),
                    str(ROOT / 'verify/arm64_tag_word_contract.c'), '-o', str(binary)],
                   check=True, capture_output=True)
    subprocess.run([str(binary)], check=True, capture_output=True)


def test_unknown_stack_read_keeps_complete_tag_storage():
    assert live_tag_word_definitions(288, 288, {None, -256}) == []
