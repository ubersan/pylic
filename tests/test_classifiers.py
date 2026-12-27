from email.message import Message
from importlib.metadata import Distribution
from unittest.mock import MagicMock

import pytest
from pytest_mock import MockerFixture
from typer.testing import CliRunner

from pylic.config import Config
from pylic.main import app


@pytest.mark.parametrize("second_header", ["Classifier", "classifier"])
@pytest.mark.parametrize(
    ("safe_licenses", "expected_exit"),
    [(["MIT License"], 1), (["MIT License", "BSD License"], 0)],
)
def test_check_requires_all_license_classifiers(
    mocker: MockerFixture, safe_licenses: list[str], expected_exit: int, second_header: str
) -> None:
    metadata = Message()
    metadata["Name"] = "example"
    metadata["Version"] = "1.0"
    metadata["Classifier"] = "License :: OSI Approved :: MIT License"
    metadata["Classifier"] = "Programming Language :: Python"
    metadata[second_header] = "License :: OSI Approved :: BSD License"
    mocker.patch("pylic.licenses.distributions", return_value=[MagicMock(Distribution, metadata=metadata)])
    mocker.patch("pylic.main.read_config", return_value=Config(safe_licenses=safe_licenses))

    result = CliRunner().invoke(app, "check")
    assert result.exit_code == expected_exit
    if expected_exit:
        assert "example (1.0): MIT License,BSD License" in result.stdout


@pytest.mark.parametrize(
    ("classifiers", "expression", "expected"),
    [
        (["OSI Approved"], None, "Legacy License"),
        (["OSI Approved", "OSI Approved :: MIT License", "OSI Approved :: MIT License"], None, "MIT License"),
        (["OSI Approved :: MIT License", "OSI Approved :: BSD License"], "Apache-2.0", "Apache-2.0"),
    ],
)
def test_list_license_precedence(
    mocker: MockerFixture, classifiers: list[str], expression: str | None, expected: str
) -> None:
    metadata = Message()
    metadata["Name"] = "example"
    metadata["Version"] = "1.0"
    metadata["License"] = "Legacy License"
    if expression is not None:
        metadata["License-Expression"] = expression
    for classifier in classifiers:
        metadata["Classifier"] = f"License :: {classifier}"
    mocker.patch("pylic.licenses.distributions", return_value=[MagicMock(Distribution, metadata=metadata)])

    result = CliRunner().invoke(app, "list")
    assert result.exit_code == 0
    assert result.stdout.strip() == f"example (1.0): {expected}"
