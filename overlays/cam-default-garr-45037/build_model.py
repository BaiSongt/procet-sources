"""Build and check a flat end mill's two-cylinder nominal envelope."""

import argparse
import json
import math
from pathlib import Path

import cadquery as cq
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer


ROOT = Path(__file__).resolve().parent
DELTA = ROOT / "default-pack-delta"


def verify(shape, cutting_radius, shank_radius, flute_length, length):
    assert len(shape.Solids()) == 1
    assert BRepCheck_Analyzer(shape.wrapped).IsValid()
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape.wrapped, box, False, False)
    bounds = box.Get()
    expected_bounds = (-shank_radius, -shank_radius, 0, shank_radius, shank_radius, length)
    assert all(math.isclose(a, b, abs_tol=1e-6) for a, b in zip(bounds, expected_bounds))
    checks = {}
    for name, radius, span, z in [
        ("cutting", cutting_radius, flute_length, 0),
        ("shank", shank_radius, length - flute_length, flute_length),
    ]:
        # Verify each full span against its volume formula and the common overall bounds.
        clip = cq.Solid.makeCylinder(2 * shank_radius, span, (0, 0, z))
        section = shape.intersect(clip)
        volume = section.Volume()
        assert math.isclose(volume, math.pi * radius**2 * span, abs_tol=1e-6)
        checks[name] = {"diameterMm": radius * 2, "spanMm": span, "volumeMm3": volume}
    assert math.isclose(shape.Volume(), sum(part["volumeMm3"] for part in checks.values()), abs_tol=1e-6)
    return {"boundsMm": bounds, "zones": checks, "volumeMm3": shape.Volume()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--definition", type=Path, default=DELTA / "definitions/cutter/garr-45037.json")
    args = parser.parse_args()
    definition = json.loads(args.definition.read_bytes())
    dimensions = definition["parameters"]
    cutting_radius = dimensions["cuttingDiameterMm"] / 2
    shank_radius = dimensions["shankDiameterMm"] / 2
    flute_length = dimensions["fluteLengthMm"]
    length = dimensions["overallLengthMm"]
    cutting = cq.Solid.makeCylinder(cutting_radius, flute_length)
    shank = cq.Solid.makeCylinder(shank_radius, length - flute_length, (0, 0, flute_length))
    shape = cutting.fuse(shank).clean()
    output = args.out / definition["geometry"]["collision"]
    output.parent.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(shape, str(output))
    brep = cq.importers.importBrep(str(output)).val()
    checks = verify(brep, cutting_radius, shank_radius, flute_length, length)
    step_path = args.out / f"{args.definition.stem}-nominal-envelope.step"
    cq.exporters.export(shape, str(step_path))
    step = cq.importers.importStep(str(step_path)).val()
    verify(step, cutting_radius, shank_radius, flute_length, length)
    print(json.dumps({"cadquery": cq.__version__, "brep": str(output), "checks": checks}, indent=2))


if __name__ == "__main__":
    main()
