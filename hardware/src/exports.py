"""Rebuild the files that ship with the project. Run with cad run."""
from pathlib import Path
from cad import export
from assembly import cabinet
from parts import fit_frame, fit_tray, frame, tray

ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    for name, part in (("frame", frame), ("tray", tray),
                       ("fit_frame", fit_frame), ("fit_tray", fit_tray)):
        export(part(), ROOT / "STL" / f"{name}.stl", tolerance=0.03)
    export(cabinet(), ROOT / "STEP/cabinet.step")
