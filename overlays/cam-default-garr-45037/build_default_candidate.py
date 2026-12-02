"""Build cam-default 0.2.7 from the exact released 0.2.6 baseline."""

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parent
DELTA = ROOT / "default-pack-delta"
BASE_SHA256 = "2d21f9980760e1733c721f0dce04314c7e8e35c9e1fb5080164250f12d093e63"
VERSION = "0.2.7"
MIN_PROCET_VERSION = "0.7.59"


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
    args = parser.parse_args()
    if digest(args.default_zip.read_bytes()) != BASE_SHA256:
        raise ValueError("Expected the pinned cam-default-0.2.6.zip")
    delta = json.loads((DELTA / "manifest-delta.json").read_bytes())
    if delta["base"] != {"id": "cam-default", "version": "0.2.6", "archiveSha256": BASE_SHA256}:
        raise ValueError("The overlay was authored for a different base archive")
    args.out.mkdir(parents=True, exist_ok=True)
    output = args.out / f"cam-default-{VERSION}.zip"
    with ZipFile(args.default_zip) as source:
        base = json.loads(source.read("manifest.json"))
        if (base["id"], base["version"], base["status"], base["dependencies"]) != (
            "cam-default", "0.2.6", "released", [],
        ):
            raise ValueError("Unexpected base manifest identity")
        manifest = {
            **base,
            "version": VERSION,
            "compatibility": {**base["compatibility"], "minProcetVersion": MIN_PROCET_VERSION},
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
                record(candidate, file["path"], verified((DELTA / file["path"]).read_bytes(), file))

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
        "minProcetVersion": MIN_PROCET_VERSION,
        "oldResources": len(base["resources"]),
        "newResources": len(manifest["resources"]),
        "unchangedPayloads": len(base["files"]),
        "newPayloads": len(delta["files"]),
        "manifestSha256": digest(manifest_bytes),
        "zipSha256": pin,
    }, indent=2))


if __name__ == "__main__":
    main()
