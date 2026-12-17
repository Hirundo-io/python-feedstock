"""Stage the rebuilt Python archives as a static Conda channel with provenance."""

import argparse
import hashlib
import io
import json
import shutil
import subprocess
import tarfile
import zipfile
from compression import zstd
from pathlib import Path

from repack import CHANNEL, PATCH, SOURCES

HERE = Path(__file__).resolve().parent
UPSTREAM_FIX = "https://github.com/python/cpython/commit/03cc8bb1ea4d62d069124cebba437e2c7145021c"


def digest(path: Path, algorithm: str) -> str:
    return hashlib.new(algorithm, path.read_bytes()).hexdigest()


def index_json(archive: Path) -> dict:
    with zipfile.ZipFile(archive) as outer:
        info = next(n for n in outer.namelist() if n.startswith("info-"))
        data = outer.read(info)
    with tarfile.open(fileobj=io.BytesIO(zstd.decompress(data))) as tar:
        member = tar.extractfile("info/index.json")
        assert member is not None
        return json.load(member)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dist", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    recipe_commit = subprocess.run(
        ["git", "-C", str(HERE), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout.strip()
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "noarch").mkdir(exist_ok=True)
    (args.out / "noarch" / "repodata.json").write_text(
        json.dumps({"info": {"subdir": "noarch"}, "packages": {}, "packages.conda": {}, "repodata_version": 1}, indent=2) + "\n"
    )
    sums = []
    archives = []
    for subdir, (source_name, source_sha256) in sorted(SOURCES.items()):
        (archive,) = (args.dist / subdir).glob("python-*.conda")
        target = args.out / subdir / archive.name
        target.parent.mkdir(exist_ok=True)
        shutil.copy2(archive, target)
        record = index_json(target) | {
            "md5": digest(target, "md5"),
            "sha256": digest(target, "sha256"),
            "size": target.stat().st_size,
        }
        (args.out / subdir / "repodata.json").write_text(
            json.dumps(
                {"info": {"subdir": subdir}, "packages": {}, "packages.conda": {archive.name: record}, "repodata_version": 1},
                indent=2,
                sort_keys=True,
            )
            + "\n"
        )
        sums.append(f"{record['sha256']}  {subdir}/{archive.name}")
        archives.append(
            {
                "archive": f"{subdir}/{archive.name}",
                "sha256": record["sha256"],
                "source_archive": f"{CHANNEL}/{subdir}/{source_name}",
                "source_sha256": source_sha256,
            }
        )
    (args.out / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    provenance = {
        "archives": archives,
        "changed_paths": [
            "lib/python3.14/http/client.py",
            "lib/python3.14/http/__pycache__/client.cpython-314.pyc",
        ],
        "fixes": ["CVE-2026-147483"],
        "patch": {"file": f"hirundo/patches/{PATCH.name}", "sha256": digest(PATCH, "sha256"), "upstream": UPSTREAM_FIX},
        "recipe": f"https://github.com/Hirundo-io/python-feedstock/tree/{recipe_commit}/hirundo",
    }
    (args.out / "provenance.json").write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n")
    shutil.copy2(HERE / "PACKAGE_README.md", args.out / "README.md")
    shutil.copy2(HERE.parent / "LICENSE.txt", args.out / "LICENSE.txt")


if __name__ == "__main__":
    main()
