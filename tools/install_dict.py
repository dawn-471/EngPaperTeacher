"""Install the offline ECDICT dictionary into data/.

The dictionary zip (~207 MB, containing stardict.db) is hosted as an asset of
this repository's GitHub Release. With no arguments the script downloads it
when missing, verifies size and SHA-256, and extracts data/stardict.db.
"""

import argparse
import hashlib
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ZIP_NAME = "ecdict-sqlite-28.zip"
RELEASE = "https://github.com/dawn-471/EngPaperTeacher/releases/download/v1.0.0"
URL = f"{RELEASE}/{ZIP_NAME}"
SIZE = 216765132
SHA256 = "ea01f76a3b3351021ce47077e89234465cc9441c8793054495320d06c0c3f3f6"


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    print(f"downloading {URL}")
    request = urllib.request.Request(URL, headers={"User-Agent": "engpaper-install-dict"})
    temp = target.with_suffix(target.suffix + ".part")
    with urllib.request.urlopen(request, timeout=120) as response:
        total = int(response.headers.get("Content-Length") or 0)
        done = 0
        with temp.open("wb") as out:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                out.write(chunk)
                done += len(chunk)
                if total:
                    print(
                        f"\r  {done * 100 // total:3d}%  {done // 1048576}/{total // 1048576} MB",
                        end="",
                        flush=True,
                    )
        print()
    temp.replace(target)


def verify(path: Path) -> None:
    size = path.stat().st_size
    if size != SIZE:
        sys.exit(f"size mismatch: {path} is {size} bytes, expected {SIZE}")
    digest = sha256_of(path)
    if digest.lower() != SHA256:
        sys.exit(f"sha256 mismatch: {path} is {digest}")


def extract(zip_path: Path) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as archive:
        names = archive.namelist()
        print("contents:", names)
        member = next((name for name in names if name.lower().endswith(".db")), None)
        if not member:
            sys.exit("no .db inside zip")
        archive.extract(member, DATA)
        source = DATA / member
        target = DATA / "stardict.db"
        if source != target:
            source.replace(target)
    print("installed:", DATA / "stardict.db")


def main() -> None:
    parser = argparse.ArgumentParser(description="Install the offline ECDICT dictionary.")
    parser.add_argument("--zip", type=Path, help="use a local zip instead of downloading")
    parser.add_argument(
        "--no-download",
        action="store_true",
        help="fail instead of downloading when the zip is missing",
    )
    parser.add_argument(
        "--force", action="store_true", help="re-extract even if data/stardict.db exists"
    )
    args = parser.parse_args()

    target = DATA / "stardict.db"
    if target.exists() and not args.force:
        print("already installed:", target)
        return

    zip_path = args.zip.expanduser() if args.zip else DATA / ZIP_NAME
    if not zip_path.exists():
        if args.no_download:
            sys.exit(f"zip not found: {zip_path}")
        download(zip_path)
    else:
        print("using local zip:", zip_path)

    verify(zip_path)
    extract(zip_path)


if __name__ == "__main__":
    main()
