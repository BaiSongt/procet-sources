"""Build cam-default 0.2.6 from the verified 0.2.5 archive."""

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
DESTINATION = ROOT / "default-pack-delta"
BASE_PIN = "5c71fbd5edcee4c677bc9d5dc8eb98c120d2f0ed0460955b41e7c2c688bc91b0"
VERSION = "0.2.6"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def as_json(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def verified(archive, file):
    data = archive.read(file["path"])
    assert len(data) == file["byteSize"] and digest(data) == file["sha256"]
    return data


def record(archive, path, data):
    entry = ZipInfo(path, (1980, 1, 1, 0, 0, 0))
    entry.external_attr = 0o100644 << 16
    archive.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=6)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("default_zip", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT / "dist-candidate")
    args = parser.parse_args()
    assert digest(args.default_zip.read_bytes()) == BASE_PIN
    delta = json.loads((DESTINATION / "manifest-delta.json").read_bytes())
    assert delta["base"] == {"id": "cam-default", "version": "0.2.5", "archiveSha256": BASE_PIN}
    args.out.mkdir(parents=True, exist_ok=True)
    output = args.out / f"cam-default-{VERSION}.zip"
    with ZipFile(args.default_zip) as source:
        base = json.loads(source.read("manifest.json"))
        assert (base["id"], base["version"], base["status"], base["dependencies"]) == (
            "cam-default", "0.2.5", "released", [],
        )
        manifest = {
            **base,
            "version": VERSION,
            "resources": [*base["resources"], *delta["resources"]],
            "files": [*base["files"], *delta["files"]],
        }
        assert len({x["code"].casefold() for x in manifest["resources"]}) == len(manifest["resources"])
        assert len({x["path"].casefold() for x in manifest["files"]}) == len(manifest["files"])
        with ZipFile(output, "w") as candidate:
            record(candidate, "manifest.json", as_json(manifest))
            for file in base["files"]:
                record(candidate, file["path"], verified(source, file))
            for file in delta["files"]:
                payload = (DESTINATION / file["path"]).read_bytes()
                assert len(payload) == file["byteSize"] and digest(payload) == file["sha256"]
                record(candidate, file["path"], payload)

    with ZipFile(output) as candidate:
        assert candidate.testzip() is None
        assert len(candidate.namelist()) == len(manifest["files"]) + 1
        assert json.loads(candidate.read("manifest.json")) == manifest
        for file in manifest["files"]:
            verified(candidate, file)
    pin = digest(output.read_bytes())
    output.with_suffix(".zip.sha256").write_text(f"{pin}  {output.name}\n", encoding="ascii")
    print(json.dumps({
        "packId": base["id"],
        "oldResources": len(base["resources"]),
        "newResources": len(manifest["resources"]),
        "unchangedPayloads": len(base["files"]),
        "newPayloads": len(delta["files"]),
        "zipSha256": pin,
    }, indent=2))


if __name__ == "__main__":
    main()
