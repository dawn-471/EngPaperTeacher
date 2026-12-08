"""Tests for tools/install_dict.py that never touch the network."""

import hashlib
import importlib.util
import zipfile
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent.parent / "tools"


def load_install_dict():
    spec = importlib.util.spec_from_file_location("install_dict", TOOLS / "install_dict.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_zip(path: Path, payload: bytes) -> None:
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("stardict.db", payload)


def test_missing_zip_without_download_exits(monkeypatch, tmp_path):
    module = load_install_dict()
    monkeypatch.setattr(module, "DATA", tmp_path)
    monkeypatch.setattr("sys.argv", ["install_dict.py", "--no-download"])
    with pytest.raises(SystemExit):
        module.main()


def test_local_zip_is_verified_and_extracted(monkeypatch, tmp_path):
    module = load_install_dict()
    payload = b"db-bytes"
    zip_path = tmp_path / "dict.zip"
    make_zip(zip_path, payload)
    monkeypatch.setattr(module, "DATA", tmp_path / "data")
    monkeypatch.setattr(module, "SIZE", zip_path.stat().st_size)
    monkeypatch.setattr(module, "SHA256", hashlib.sha256(zip_path.read_bytes()).hexdigest())
    monkeypatch.setattr("sys.argv", ["install_dict.py", "--zip", str(zip_path)])
    module.main()
    assert (tmp_path / "data" / "stardict.db").read_bytes() == payload


def test_size_mismatch_is_rejected(monkeypatch, tmp_path):
    module = load_install_dict()
    zip_path = tmp_path / "dict.zip"
    make_zip(zip_path, b"db-bytes")
    monkeypatch.setattr(module, "DATA", tmp_path / "data")
    monkeypatch.setattr(module, "SIZE", 1)
    monkeypatch.setattr("sys.argv", ["install_dict.py", "--zip", str(zip_path)])
    with pytest.raises(SystemExit):
        module.main()
    assert not (tmp_path / "data" / "stardict.db").exists()
