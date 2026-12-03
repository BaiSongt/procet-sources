"""Build a default resource pack from a pinned archive and one source overlay."""

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parent
DELTA = ROOT / "default-pack-delta"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verified(data, file):
    if len(data) != file["byteSize"] or digest(data) != file["sha256"]:
        raise ValueError(f"File metadata does not match payload: {file['path']}")
    return data


def record(archive, path, data):
    entry = ZipInfo(path, (1980, 1, 1, 0, 0, 0))
    entry.external_attr = 0o100644 << 16
    archive.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=6)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("default_zip", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--overlay", type=Path, default=DELTA, help="Directory containing manifest-delta.json")
    args = parser.parse_args()
    delta = json.loads((args.overlay / "manifest-delta.json").read_bytes())
    pin = delta["base"]
    target = delta["target"]
    if pin["id"] != "cam-default" or digest(args.default_zip.read_bytes()) != pin["archiveSha256"]:
        raise ValueError(f"Expected the pinned cam-default-{pin['version']}.zip")
    args.out.mkdir(parents=True, exist_ok=True)
    output = args.out / f"cam-default-{target['version']}.zip"
    if output.resolve() == args.default_zip.resolve():
        raise ValueError("The resource overlay cannot overwrite its input archive")
    with ZipFile(args.default_zip) as source:
        base = json.loads(source.read("manifest.json"))
        if (base["id"], base["version"], base["status"], base["dependencies"]) != (
            pin["id"], pin["version"], "released", [],
        ):
            raise ValueError("Unexpected base manifest identity")
        manifest = {
            **base,
            "version": target["version"],
            "compatibility": {**base["compatibility"], "minProcetVersion": target["minProcetVersion"]},
            "resources": [*base["resources"], *delta["resources"]],
            "files": [*base["files"], *delta["files"]],
        }
        if len({r["code"].casefold() for r in manifest["resources"]}) != len(manifest["resources"]):
            raise ValueError("Overlay resource code collides with the baseline")
        if len({r["path"].casefold() for r in manifest["files"]}) != len(manifest["files"]):
            raise ValueError("Overlay file path collides with the baseline")
        manifest_bytes = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        with ZipFile(output, "w") as candidate:
            record(candidate, "manifest.json", manifest_bytes)
            for file in base["files"]:
                record(candidate, file["path"], verified(source.read(file["path"]), file))
            for file in delta["files"]:
                record(candidate, file["path"], verified((args.overlay / file["path"]).read_bytes(), file))

    with ZipFile(output) as archive:
        if archive.testzip() is not None or len(archive.namelist()) != len(manifest["files"]) + 1:
            raise ValueError("Candidate archive failed CRC or inventory verification")
        if archive.read("manifest.json") != manifest_bytes:
            raise ValueError("Candidate manifest changed")
        for file in manifest["files"]:
            verified(archive.read(file["path"]), file)
    pin = digest(output.read_bytes())
    output.with_suffix(".zip.sha256").write_text(f"{pin}  {output.name}\n", encoding="ascii")
    print(json.dumps({
        "packId": base["id"],
        "minProcetVersion": target["minProcetVersion"],
        "oldResources": len(base["resources"]),
        "newResources": len(manifest["resources"]),
        "unchangedPayloads": len(base["files"]),
        "newPayloads": len(delta["files"]),
        "manifestSha256": digest(manifest_bytes),
        "zipSha256": pin,
    }, indent=2))


if __name__ == "__main__":
    main()
