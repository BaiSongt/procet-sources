"""Build and check the independent EIKOSHA CSMT nominal envelope."""

import argparse
import json
import math
from pathlib import Path

import cadquery as cq
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer


DEFINITION = (
    Path(__file__).resolve().parent
    / "default-pack-delta/definitions/cutter/eiko-csmt-d2p5-w0p5.json"
)


def verify(shape, sections):
    assert len(shape.Solids()) == 1 and BRepCheck_Analyzer(shape.wrapped).IsValid()
    radius = max(radius for _, radius, _, _ in sections)
    end = sum(span for _, _, span, _ in sections)
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape.wrapped, box, False, False)
    bounds = box.Get()
    assert all(math.isclose(a, b, abs_tol=1e-6) for a, b in zip(bounds, (-radius, -radius, 0, radius, radius, end)))
    volumes = {}
    for name, section_radius, span, start in sections:
        clip = cq.Solid.makeCylinder(2 * radius, span, (0, 0, start))
        actual = shape.intersect(clip).Volume()
        assert math.isclose(actual, math.pi * section_radius**2 * span, abs_tol=1e-6)
        volumes[name] = actual
    assert math.isclose(shape.Volume(), sum(volumes.values()), abs_tol=1e-6)
    return {"boundsMm": bounds, "sectionVolumesMm3": volumes, "volumeMm3": shape.Volume()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    definition = json.loads(DEFINITION.read_bytes())
    parameters = definition["parameters"]
    cutter = parameters["shape"]
    width = cutter["cutting_width_mm"]
    neck = cutter["neck_length_mm"]
    shoulder = width + neck
    length = parameters["overallLengthMm"]
    assert parameters["fluteLengthMm"] == width and parameters["shoulderLengthMm"] == shoulder
    sections = (
        ("disk", parameters["cuttingDiameterMm"] / 2, width, 0),
        ("neck", cutter["neck_diameter_mm"] / 2, neck, width),
        ("shank", parameters["shankDiameterMm"] / 2, length - shoulder, shoulder),
    )
    solids = tuple(cq.Solid.makeCylinder(radius, span, (0, 0, start)) for _, radius, span, start in sections)
    result = solids[0].fuse(*solids[1:]).clean()
    brep = args.out / definition["geometry"]["collision"]
    brep.parent.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(result, str(brep))
    step = args.out / "eiko-csmt-d2p5-w0p5.step"
    cq.exporters.export(result, str(step))
    checks = verify(cq.importers.importBrep(str(brep)).val(), sections)
    verify(cq.importers.importStep(str(step)).val(), sections)
    print(json.dumps({"cadquery": cq.__version__, "checks": checks}, indent=2))


if __name__ == "__main__":
    main()
