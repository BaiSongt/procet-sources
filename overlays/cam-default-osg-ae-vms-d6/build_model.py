"""Regenerate both BReps using the pinned cam-default BT40 holder."""

import argparse
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import OCP
from OCP.BinTools import BinTools
from OCP.BRep import BRep_Builder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.BRepTools import BRepTools
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopTools import TopTools_ListOfShape
from OCP.TopoDS import TopoDS_Shape
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt, gp_Trsf, gp_Vec


BASE_SHA = "d7a7113c2c34998abaa69790bb86f543cbec01d2b4dad7f938a233d0d25c0485"
HOLDER = "assets/procedural/holder/tcat-h-bt40-shrink-fit-d6-6-a80.brep"
HOLDER_SHA = "0c0777933303f31843c17630de0979525b6348f0cd6f58a191bf7cb1532d808c"
STICKOUT = 25
CUTTER = "assets/procedural/cutter/osg-8555860-envelope.brep"
ASSEMBLY = "assets/procedural/tool_assembly/ref-a-osg-8555860-d6-bt40-envelope.brep"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def translate_z(shape, z_mm):
    transform = gp_Trsf()
    transform.SetTranslation(gp_Vec(0, 0, z_mm))
    return BRepBuilderAPI_Transform(shape, transform, True).Shape()


def solid_union(rod, holder):
    left, right = TopTools_ListOfShape(), TopTools_ListOfShape()
    left.Append(rod)
    right.Append(holder)
    operation = BRepAlgoAPI_Fuse()
    operation.SetArguments(left)
    operation.SetTools(right)
    operation.SetNonDestructive(True)
    operation.SetFuzzyValue(0)
    operation.Build()
    if not operation.IsDone():
        raise ValueError("Cannot fuse the reference cutter and holder")
    result = operation.Shape()
    if result.IsNull() or not BRepCheck_Analyzer(result).IsValid():
        raise ValueError("Invalid reference assembly")
    solids = TopExp_Explorer(result, TopAbs_SOLID)
    if not solids.More():
        raise ValueError("Reference assembly has no solid")
    solids.Next()
    if solids.More():
        raise ValueError("Reference assembly must contain one solid")
    return result


def read_holder(path, data):
    path.write_bytes(data)
    shape = TopoDS_Shape()
    if b"Open CASCADE Topology" in data[:60]:
        loaded = BinTools.Read_s(shape, str(path))
    else:
        loaded = BRepTools.Read_s(shape, str(path), BRep_Builder())
    if not loaded or shape.IsNull() or not BRepCheck_Analyzer(shape).IsValid():
        raise ValueError("Cannot read the pinned holder geometry")
    return shape


def write_model(root, relative_path, shape):
    target = root / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    if not BinTools.Write_s(shape, str(target)):
        raise ValueError(f"Cannot write {target}")
    print(f"{digest(target.read_bytes())}  {relative_path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("default_zip", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if OCP.__version__ != "7.8.1.1":
        raise ValueError("Use cadquery-ocp==7.8.1.1 to reproduce the BRep bytes")
    if digest(args.default_zip.read_bytes()) != BASE_SHA:
        raise ValueError("Expected the pinned cam-default-0.2.11.zip")
    with ZipFile(args.default_zip) as archive:
        holder_bytes = archive.read(HOLDER)
    if digest(holder_bytes) != HOLDER_SHA:
        raise ValueError("The BT40 D6 A80 holder changed")
    with TemporaryDirectory() as temporary:
        holder = read_holder(Path(temporary) / "holder.brep", holder_bytes)
    tool_axis = gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1))
    cutter = BRepPrimAPI_MakeCylinder(tool_axis, 3, 60).Shape()
    tip_frame = solid_union(cutter, translate_z(holder, STICKOUT))
    write_model(args.out, CUTTER, cutter)
    write_model(args.out, ASSEMBLY, translate_z(tip_frame, -STICKOUT))


if __name__ == "__main__":
    main()
