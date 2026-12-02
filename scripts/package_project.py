"""Package a committed Git snapshot with source hashes and a stable folder name."""

import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]

def package(destination: Path, ref: str = "HEAD", *, root: Path = ROOT) -> Path:
    """Export a specific commit, never local edits or untracked files; do not overwrite."""
    destination = destination.expanduser().resolve()
    if destination.exists():
        raise FileExistsError(f"Output already exists: {destination}")
    commit = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}"],
        text=True, stderr=subprocess.PIPE,
    ).strip()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="career-release-", dir=destination.parent) as temporary:
        staged = Path(temporary) / "snapshot.zip"
        subprocess.run(["git", "-C", str(root), "archive", "--format=zip",
                        "--prefix=Career-Intelligence/", f"--output={staged}", commit],
                       check=True, capture_output=True)
        with ZipFile(staged, "a", ZIP_DEFLATED) as archive:
            hashes = {item.filename: hashlib.sha256(archive.read(item)).hexdigest()
                      for item in archive.infolist() if not item.is_dir()}
            manifest = {"format_version": 1, "commit": commit, "sha256": hashes}
            metadata = ZipInfo("RELEASE.json", date_time=(1980, 1, 1, 0, 0, 0))
            metadata.compress_type = ZIP_DEFLATED
            archive.writestr(metadata, json.dumps(manifest, indent=2, sort_keys=True) + "\n")
            if archive.testzip() is not None:
                raise ValueError("Release ZIP integrity check failed.")
        # Exclusive creation also handles a destination created while Git was running.
        with destination.open("xb") as target, staged.open("rb") as source:
            shutil.copyfileobj(source, target)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT.parent / "Career-Intelligence.zip")
    parser.add_argument("--ref", default="HEAD", help="Commit, branch, or tag to package (default: HEAD)")
    args = parser.parse_args()
    try:
        print(package(args.output, args.ref))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Unable to package release: {exc}\n")
