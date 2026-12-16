"""Detect tag-word stride, sibling-lane and invalidation regressions."""
import pathlib
import subprocess
import pytest

@pytest.mark.parametrize("capacity", [64, 192, 320, 512])
def test_tag_word_layout_preserves_all_nibbles_and_guard_bytes(tmp_path, capacity):
    root = pathlib.Path(__file__).resolve().parents[1]
    binary = tmp_path / "tag-word-contract"
    subprocess.run(["cc", "-O2", f"-DCAPACITY={capacity}",
                    "-DEXPECTED_WORD_BYTES=4", "-I", str(root),
                    str(root / "verify/arm64_tag_word_contract.c"),
                    "-o", str(binary)], check=True, capture_output=True)
    subprocess.run([str(binary)], check=True, capture_output=True)
