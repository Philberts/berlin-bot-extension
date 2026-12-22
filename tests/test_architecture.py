"""Check Clean Architecture dependency rules."""

import ast
import sys

from importlib.util import resolve_name
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "berlin_day_planner"
CONTEXT = f"{PACKAGE}.data_preparation"

CONTEXT_PATH = (
    PROJECT_ROOT / PACKAGE / "data_preparation"
)


def get_imports(file_path: Path):
    """Extract imported names without executing the module."""
    tree = ast.parse(
        file_path.read_text(encoding="utf-8-sig")
    )

    package = ".".join(
        file_path.relative_to(PROJECT_ROOT).parent.parts
    )

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name

        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""

            if node.level:
                module = resolve_name(
                    "." * node.level + module,
                    package,
                )

            for alias in node.names:
                yield node.lineno, f"{module}.{alias.name}"


def find_forbidden_imports(
    layer: str,
    allowed_prefixes: tuple[str, ...],
) -> list[str]:
    """Return imports that violate the allowed dependencies."""
    violations = []
    layer_path = CONTEXT_PATH / layer

    assert layer_path.is_dir(), f"Missing layer: {layer_path}"

    for file_path in sorted(layer_path.rglob("*.py")):
        for line, module in get_imports(file_path):
            root_module = module.split(".")[0]

            if root_module in sys.stdlib_module_names:
                continue

            if any(
                module == prefix
                or module.startswith(prefix + ".")
                for prefix in allowed_prefixes
            ):
                continue

            relative_path = file_path.relative_to(PROJECT_ROOT)

            violations.append(
                f"{relative_path}:{line} imports {module}"
            )

    return violations


def test_data_preparation_domain_imports():
    allowed = (
        "pandas",
        "numpy",
        f"{CONTEXT}.domain",
        f"{PACKAGE}.shared",
    )

    violations = find_forbidden_imports("domain", allowed)

    assert not violations, "\n".join(violations)


def test_data_preparation_application_imports():
    allowed = (
        f"{CONTEXT}.application",
        f"{CONTEXT}.domain",
        f"{PACKAGE}.shared",
    )

    violations = find_forbidden_imports("application", allowed)

    assert not violations, "\n".join(violations)
