"""Build and verify independent OSG 8555900 reference geometry with CadQuery 2.7."""

import argparse
import json
import math
from pathlib import Path

import cadquery as cq
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer


ROOT = Path(__file__).resolve().parent
DEFINITION = ROOT / "default-pack-delta/definitions/cutter/osg-8555900.json"


def valid_solid(shape):
    assert len(shape.Solids()) == 1
    assert BRepCheck_Analyzer(shape.wrapped).IsValid()


def dimensions(shape):
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape.wrapped, box, False, False)
    xmin, ymin, zmin, xmax, ymax, zmax = box.Get()
    assert abs(zmin) < 1e-5
    return [xmax - xmin, ymax - ymin, zmax - zmin]


def make_display(envelope, radius, flute_length, flute_count):
    # Equal indexing and the midpoint helix are display approximations. The
    # catalog gives a range, rather than the tool's individual flute geometry.
    helix_deg = 38.5
    overrun = 0.01
    length = flute_length + overrun
    angle = math.degrees(length * math.tan(math.radians(helix_deg)) / radius)
    flute = (
        cq.Workplane("XY", origin=(0, 0, -overrun))
        .moveTo(radius * 0.94, 0)
        .circle(radius * 0.29)
        .twistExtrude(length, angle, combine=False)
        .val()
    )
    flutes = [
        flute.rotate((0, 0, 0), (0, 0, 1), i * 360 / flute_count)
        for i in range(flute_count)
    ]
    return envelope.cut(*flutes).clean()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "generated")
    args = parser.parse_args()
    definition = json.loads(DEFINITION.read_text(encoding="utf-8"))
    cutter = definition["parameters"]
    radius = 0.5 * cutter["cuttingDiameterMm"]
    length = cutter["overallLengthMm"]
    assert cutter["shankDiameterMm"] == cutter["cuttingDiameterMm"]
    envelope = cq.Solid.makeCylinder(radius, length)
    display = make_display(envelope, radius, cutter["fluteLengthMm"], cutter["fluteCount"])
    geometric_checks = {}
    for label, shape in [("display", display), ("collision", envelope)]:
        valid_solid(shape)
        expected = [2 * radius, 2 * radius, length]
        assert all(abs(a - b) < 1e-4 for a, b in zip(dimensions(shape), expected))
        path = args.out / definition["geometry"][label]
        path.parent.mkdir(parents=True, exist_ok=True)
        cq.exporters.export(shape, str(path))
        brep = cq.importers.importBrep(str(path)).val()
        valid_solid(brep)
        assert abs(brep.Volume() - shape.Volume()) < 1e-5
        geometric_checks[label] = {"boundsMm": dimensions(brep), "volumeMm3": brep.Volume()}
    step_path = args.out / "osg-8555900-reference.step"
    cq.exporters.export(display, str(step_path))
    reread = cq.importers.importStep(str(step_path)).val()
    valid_solid(reread)
    assert abs(reread.Volume() - display.Volume()) < 1e-4
    assert 0 < display.Volume() < envelope.Volume()
    assert abs(display.intersect(envelope).Volume() - display.Volume()) < 1e-4
    print(json.dumps({"cadquery": cq.__version__, "checks": geometric_checks}, indent=2))


if __name__ == "__main__":
    main()
