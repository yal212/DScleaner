"""Tests for the DScleaner core logic."""

import os
import stat

import pytest

from dscleaner.cleaner import DS_STORE, delete_files, find_ds_store


def _make_ds_store(directory):
    path = directory / DS_STORE
    path.write_bytes(b"\x00" * 16)
    return path


def test_find_ds_store_recurses(tmp_path):
    _make_ds_store(tmp_path)
    sub = tmp_path / "a" / "b"
    sub.mkdir(parents=True)
    _make_ds_store(sub)
    (tmp_path / "keep.txt").write_text("hi")

    result = find_ds_store(tmp_path)

    assert len(result.paths) == 2
    assert all(p.name == DS_STORE for p in result.paths)


def test_find_ds_store_empty(tmp_path):
    (tmp_path / "regular.txt").write_text("nothing here")
    result = find_ds_store(tmp_path)
    assert result.paths == []


def test_delete_files_removes_and_counts(tmp_path):
    p1 = _make_ds_store(tmp_path)
    sub = tmp_path / "nested"
    sub.mkdir()
    p2 = _make_ds_store(sub)

    result = delete_files([p1, p2])

    assert result.deleted == 2
    assert result.freed_bytes == 32
    assert result.skipped == []
    assert not p1.exists()
    assert not p2.exists()


@pytest.mark.skipif(os.geteuid() == 0, reason="root bypasses permission checks")
def test_delete_files_skips_unremovable(tmp_path):
    locked_dir = tmp_path / "locked"
    locked_dir.mkdir()
    target = _make_ds_store(locked_dir)
    # Remove write/execute on the directory so the child cannot be unlinked.
    locked_dir.chmod(stat.S_IRUSR)
    try:
        result = delete_files([target])
        assert result.deleted == 0
        assert target in result.skipped
    finally:
        locked_dir.chmod(stat.S_IRWXU)
