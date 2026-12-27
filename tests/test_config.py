from pathlib import Path

import pytest

from pylic.config import Config, read_config


def test_unknown_keys_are_reported_together(tmp_path: Path) -> None:
    path = tmp_path / "pyproject.toml"
    path.write_text('[tool.pylic]\nunsafe_package = ["example"]\nsafe_license = ["MIT"]\n')

    with pytest.raises(ValueError, match="safe_license, unsafe_package"):
        read_config(str(path))


def test_only_pylic_keys_are_checked(tmp_path: Path) -> None:
    path = tmp_path / "pyproject.toml"
    path.write_text(
        '[tool.other]\ncustom = true\n[tool.pylic]\nsafe_licenses = ["MIT"]\nunsafe_packages = ["example"]\n'
    )

    assert read_config(str(path)) == Config(safe_licenses=["MIT"], unsafe_packages=["example"])
