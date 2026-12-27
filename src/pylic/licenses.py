from dataclasses import dataclass
from importlib.metadata import Distribution, distributions

from license_expression import ExpressionError, ExpressionParseError, get_spdx_licensing

spdx = get_spdx_licensing()


@dataclass
class Package:
    name: str
    licenses: list[str]
    version: str


def read_all_installed_packages_metadata() -> list[Package]:
    installed_packages: list[Package] = []

    for distribution in distributions():
        licenses = _read_license_expression_from_metadata(distribution)

        if licenses == ["unknown"]:
            licenses = _read_licenses_from_classifiers(distribution)
        if licenses in (["unknown"], ["OSI Approved"]):
            licenses = [_read_license_from_metadata(distribution, fallback=licenses[0])]

        installed_packages.append(
            Package(
                licenses=licenses,
                name=distribution.metadata["Name"],
                version=distribution.metadata["Version"],
            )
        )

    return installed_packages


def _read_licenses_from_classifiers(distribution: Distribution) -> list[str]:
    licenses: list[str] = []
    # PackageMetadata's protocol omits the mapping methods available at runtime.
    for key, content in distribution.metadata.items():  # ty: ignore[unresolved-attribute]
        if key.lower() == "classifier":
            parts = [part.strip() for part in content.split("::")]
            if parts[0] == "License" and parts[-1] not in licenses:
                licenses.append(parts[-1])

    # The generic OSI category can accompany more specific classifiers.
    if len(licenses) > 1 and "OSI Approved" in licenses:
        licenses.remove("OSI Approved")
    return licenses or ["unknown"]


def _read_license_from_metadata(distribution: Distribution, fallback: str = "unknown") -> str:
    return distribution.metadata.get("License", fallback)  # ty: ignore[unresolved-attribute]


def _read_license_expression_from_metadata(distribution: Distribution, fallback: str = "unknown") -> list[str]:
    expr = distribution.metadata.get("License-Expression")  # ty: ignore[unresolved-attribute]
    if expr is None:
        return [fallback]

    try:
        parsed = spdx.parse(expr, validate=True)
        return [str(symbol) for symbol in sorted(parsed.symbols)]
    except (ExpressionError, ExpressionParseError):
        pass

    return [expr]
