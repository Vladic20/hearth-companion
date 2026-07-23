import ast
from pathlib import Path
import pytest


def test_packages_do_not_import_node():
    """Verify that packages/* modules do not import anything from node/."""
    root_dir = Path(__file__).resolve().parents[2]
    packages_dir = root_dir / "packages"
    
    assert packages_dir.exists(), f"Packages directory not found at {packages_dir}"
    
    py_files = list(packages_dir.rglob("*.py"))
    assert len(py_files) > 0, "No python files found in packages/"
    
    violations = []
    
    for py_file in py_files:
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except Exception as e:
            violations.append(f"Failed to parse {py_file}: {e}")
            continue
            
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "node" or alias.name.startswith("node."):
                        violations.append(f"{py_file}:{node.lineno} imports '{alias.name}'")
            elif isinstance(node, ast.ImportFrom):
                if node.module == "node" or (node.module and node.module.startswith("node.")):
                    violations.append(f"{py_file}:{node.lineno} imports from '{node.module}'")
                    
    assert not violations, "Package isolation violation(s) found:\n" + "\n".join(violations)
