"""The direction of the imports, read from the source files. Nothing of the application runs.

A package may import itself and the layers below it. Between the packages of one layer,
no chain of imports may come back to where it started.
"""

import ast
from collections.abc import Iterator
from dataclasses import dataclass
from functools import cache
from graphlib import CycleError, TopologicalSorter
from importlib.util import resolve_name
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[2]

# From the lowest to the highest. Names on one line do not import each other.
LAYERS = (
    ("core",),
    ("infrastructure",),
    ("modules",),
    ("ai",),
    ("sitewide",),
    ("api", "worker", "commands", "registry"),
    ("main", "manage"),
    ("openapi_export",),
)
SQL_METHODS = {"execute", "commit"}
RANKS = {name: rank for rank, names in enumerate(LAYERS) for name in names}


@dataclass(frozen=True)
class Import:
    """One imported name, and where it is written."""

    file: str
    line: int
    source: str
    target: str

    def __str__(self) -> str:
        return f"{self.file}:{self.line} imports {self.target}"


def read_sources(folder: str) -> Iterator[tuple[Path, ast.Module]]:
    for path in sorted((BACKEND / folder).rglob("*.py")):
        yield path, ast.parse(path.read_text(encoding="utf-8"))


def read_targets(node: ast.AST, package: str) -> list[str]:
    if isinstance(node, ast.Import):
        return [name.name for name in node.names]
    if isinstance(node, ast.ImportFrom):
        module = resolve_name("." * node.level + (node.module or ""), package)
        return [f"{module}.{name.name}" for name in node.names]
    return []


@cache
def read_imports() -> tuple[Import, ...]:
    """Return what the application imports from itself, even inside a function."""
    found = []
    for path, tree in read_sources("app"):
        file = path.relative_to(BACKEND)
        parts = file.with_suffix("").parts
        for node in ast.walk(tree):
            for target in read_targets(node, ".".join(parts[:-1])):
                if target.startswith("app."):
                    line = getattr(node, "lineno", 0)
                    found.append(Import(file.as_posix(), line, ".".join(parts), target))
    return tuple(found)


def package_of(name: str, layer: str) -> str | None:
    """Return the package that holds a name: `outbox` for `app.modules.outbox.service`."""
    parts = name.split(".")
    return parts[2] if parts[1] == layer and len(parts) > 2 and parts[2] != "__init__" else None


def test_every_part_of_the_application_has_a_layer() -> None:
    parts = {path.stem for path in (BACKEND / "app").iterdir() if path.suffix == ".py"}
    parts |= {path.parent.name for path in (BACKEND / "app").glob("*/__init__.py")}

    assert parts - {"__init__"} == set(RANKS), "Give each part of app/ a place in LAYERS."


def test_no_import_goes_up() -> None:
    wrong = []
    for one in read_imports():
        source, target = one.source.split(".")[1], one.target.split(".")[1]
        if source != target and RANKS[source] <= RANKS[target]:
            wrong.append(f"{one}: `{source}` must not depend on `{target}`")

    assert not wrong, "\n" + "\n".join(wrong)


@pytest.mark.parametrize("layer", ["modules", "ai", "sitewide"])
def test_no_packages_import_each_other_in_a_circle(layer: str) -> None:
    links: dict[tuple[str, str], list[Import]] = {}
    needs: dict[str, set[str]] = {}
    for one in read_imports():
        source, target = package_of(one.source, layer), package_of(one.target, layer)
        if source and target and source != target:
            links.setdefault((source, target), []).append(one)
            needs.setdefault(source, set()).add(target)
    assert needs, f"No import was read in app/{layer}."

    try:
        TopologicalSorter(needs).prepare()
    except CycleError as error:
        # Each package of the list is needed by the next one.
        circle = error.args[1]
        steps = zip(circle[1:], circle, strict=False)
        lines = [str(one) for step in steps for one in links[step]]
        pytest.fail(f"{' <- '.join(circle)}\n" + "\n".join(lines), pytrace=False)


def test_the_endpoints_contain_no_sql() -> None:
    wrong = []
    for path, tree in read_sources("app/api"):
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            called = node.func
            name = getattr(called, "id", None) or getattr(called, "attr", None)
            if name == "select" or (isinstance(called, ast.Attribute) and name in SQL_METHODS):
                wrong.append(f"{path.relative_to(BACKEND).as_posix()}:{node.lineno} calls {name}()")

    assert not wrong, "Move it to a service:\n" + "\n".join(wrong)
