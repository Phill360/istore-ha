"""Validate the installable source tree and produce a manual-install archive.

Uses only the standard library; does not import Home Assistant or contact iStore.
"""

import ast
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = ROOT / "custom_components" / "istore_heatpump"


def validate():
    hacs = json.loads((ROOT / "hacs.json").read_text(encoding="utf-8"))
    manifest = json.loads((COMPONENT / "manifest.json").read_text(encoding="utf-8"))
    assert hacs["name"]
    assert manifest["domain"] == COMPONENT.name
    assert re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"])
    for key in ("documentation", "issue_tracker"):
        assert manifest[key].startswith("https://github.com/Phill360/istore-ha")
    assert manifest["codeowners"] == ["@Phill360"]
    assert "platforms" not in manifest, "Platforms belong in async_setup_entry"
    assert (ROOT / "LICENSE").is_file()
    assert (COMPONENT / "brand" / "icon.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    assert [p.name for p in (ROOT / "custom_components").iterdir() if p.is_dir()] == [COMPONENT.name]

    python_files = sorted(COMPONENT.glob("*.py"))
    for path in python_files:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level == 1 and node.module:
                assert (COMPONENT / f"{node.module}.py").is_file(), node.module

    strings = json.loads((COMPONENT / "strings.json").read_text(encoding="utf-8"))
    english = json.loads((COMPONENT / "translations" / "en.json").read_text(encoding="utf-8"))
    assert english == strings
    config_tree = ast.parse((COMPONENT / "config_flow.py").read_text(encoding="utf-8"))
    for node in ast.walk(config_tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr == "Required":
                key = ast.literal_eval(node.args[0])
                assert key in strings["config"]["step"]["user"]["data"]

    output = ROOT / "dist" / "istore-heatpump.zip"
    output.parent.mkdir(exist_ok=True)
    files = sorted(p for p in COMPONENT.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    files += [ROOT / "LICENSE"]
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.relative_to(ROOT).as_posix())
    with ZipFile(output) as archive:
        assert archive.testzip() is None
        assert "custom_components/istore_heatpump/__init__.py" in archive.namelist()
        assert "custom_components/istore_heatpump/manifest.json" in archive.namelist()
        assert not any(".git" in name or "__pycache__" in name for name in archive.namelist())
    print(f"Validated JSON, translations, {len(python_files)} Python modules, local imports and ZIP ({len(files)} files).")
    print(f"Manual-install archive: {output}")


if __name__ == "__main__":
    validate()
