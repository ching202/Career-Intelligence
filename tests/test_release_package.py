"""Check release contents with isolated Git histories and real ZIPs."""

import hashlib
import json
import subprocess
from zipfile import ZipFile

import pytest

from scripts.package_project import package


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE).decode().strip()


def commit(root):
    git(root, "add", ".")
    git(root, "-c", "user.name=Release test", "-c", "user.email=release-test@example.invalid",
        "commit", "--no-gpg-sign", "-m", "Synthetic release fixture")
    return git(root, "rev-parse", "HEAD")


@pytest.fixture
def repository(tmp_path):
    root = tmp_path / "arbitrary-clone-name"
    root.mkdir()
    git(root, "init", "--initial-branch=main")
    git(root, "config", "core.autocrlf", "false")
    (root / "app.py").write_bytes(b"print('committed version')\n")
    for directory in [".github/workflows", ".streamlit", "evidence"]:
        (root / directory).mkdir(parents=True)
    (root / ".github/workflows/tests.yml").write_text("name: Test fixture\n", encoding="utf-8")
    (root / ".streamlit/config.toml").write_text("[server]\nheadless = true\n", encoding="utf-8")
    with ZipFile(root / "evidence/download.zip", "w") as archive:
        archive.writestr("example.csv", "job_id\nSYNTHETIC-1\n")
    return root, commit(root)


def test_release_keeps_committed_evidence_and_hashes_without_local_files(repository, tmp_path):
    root, sha = repository
    (root / "app.py").write_text("uncommitted edit", encoding="utf-8")
    (root / ".env.local").write_text("SYNTHETIC_TEST_VALUE=not-a-secret", encoding="utf-8")
    (root / "personal.csv").write_text("synthetic,untracked\n", encoding="utf-8")
    target = package(tmp_path / "release.zip", root=root)
    with ZipFile(target) as archive:
        names = set(archive.namelist())
        assert "Career-Intelligence/evidence/download.zip" in names
        assert "Career-Intelligence/.github/workflows/tests.yml" in names
        assert "Career-Intelligence/.streamlit/config.toml" in names
        assert not any(".env.local" in name or "personal.csv" in name or "/.git/" in name for name in names)
        assert archive.read("Career-Intelligence/app.py") == b"print('committed version')\n"
        manifest = json.loads(archive.read("RELEASE.json"))
        assert manifest["commit"] == sha and manifest["format_version"] == 1
        assert set(manifest["sha256"]) == {item.filename for item in archive.infolist() if not item.is_dir()} - {"RELEASE.json"}
        for name, expected in manifest["sha256"].items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == expected
    assert (root / "app.py").read_text() == "uncommitted edit"


def test_explicit_revision_packages_that_version(repository, tmp_path):
    root, earlier = repository
    (root / "app.py").write_text("new committed version", encoding="utf-8")
    commit(root)
    with ZipFile(package(tmp_path / "earlier.zip", earlier, root=root)) as archive:
        assert json.loads(archive.read("RELEASE.json"))["commit"] == earlier
        assert archive.read("Career-Intelligence/app.py") == b"print('committed version')\n"


def test_existing_output_is_preserved(repository, tmp_path):
    root, _ = repository
    target = tmp_path / "release.zip"
    target.write_bytes(b"Existing artifact")
    with pytest.raises(FileExistsError):
        package(target, root=root)
    assert target.read_bytes() == b"Existing artifact"


def test_invalid_revision_does_not_leave_a_partial_zip(repository, tmp_path):
    root, _ = repository
    target = tmp_path / "invalid.zip"
    with pytest.raises(subprocess.CalledProcessError):
        package(target, "missing-reference", root=root)
    assert not target.exists()


def test_new_destination_directory_is_created(repository, tmp_path):
    root, sha = repository
    target = package(tmp_path / "new-directory" / "release.zip", sha, root=root)
    with ZipFile(target) as archive:
        assert archive.testzip() is None
        assert json.loads(archive.read("RELEASE.json"))["commit"] == sha
