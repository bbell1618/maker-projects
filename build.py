"""Run from the repository root. Pass folder names for a partial rebuild."""
import runpy
import sys
from pathlib import Path

from workshop import check_assembly, export, render


def build(project):
    cad = Path(project) / "cad"
    dest = cad / "export"
    dest.mkdir(exist_ok=True)
    model = runpy.run_path(str(cad / "model.py"))
    parts = {key: export(part, dest / key) for key, part in model["parts"].items()}
    for name, (eye, layout) in model["views"].items():
        check_assembly(model["parts"], layout)
        render(cad / f"{name}.png", [(parts[k], *args) for k, *args in layout], eye)


if __name__ == "__main__":
    for project in sys.argv[1:] or sorted(p.parts[0] for p in Path(".").glob("*/cad/model.py")):
        build(project)
