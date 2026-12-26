"""hyprmuse's own release rule: which paths `.release-exempt` lets change without a
version raise, as `scripts/release raised` reads it. The script itself is the
template's and tested there (agent-estate's tests/release_test.py); this pins the
repo's list, so that widening a line (say `packaging/aur` for its PKGBUILD) fails
here."""

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def repo(tmp_path):
    """A repository holding this checkout's scripts/release, .release-exempt and
    pyproject.toml (the version), with one commit, which is also origin's main."""
    for name in ("scripts/release", ".release-exempt", "pyproject.toml"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, tmp_path / name)
    git(tmp_path, "init", "--quiet")
    git(tmp_path, "add", "--all")
    git(tmp_path, "commit", "--quiet", "-m", "base")
    git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    return tmp_path


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],  # noqa: S603, S607
                   cwd=cwd, check=True)


def raised(repo, path):
    """`scripts/release raised main`'s exit status for a commit that touches ``path``
    alone, leaving the version as it is: 0 when the path is exempt, 1 when released."""
    target = repo / path
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as f:  # pyproject.toml must stay readable
        f.write("# x\n")
    git(repo, "add", "--all")
    git(repo, "commit", "--quiet", "-m", path)
    return subprocess.run(["sh", "scripts/release", "raised", "main"], cwd=repo,  # noqa: S607
                          check=False).returncode


@pytest.mark.parametrize("path", [
    "packaging/aur/Jenkinsfile", "packaging/pypi/Jenkinsfile", "packaging/aur/PKGBUILD",
    "packaging/aur/.SRCINFO", "assets/logo.svg", "README.md", "docs/x.md", "tests/test_x.py"])
def test_a_change_to_an_exempt_path_alone_needs_no_raise(repo, path):
    assert raised(repo, path) == 0


@pytest.mark.parametrize("path", [
    "hyprmuse/cli.py", "quote.py", "uv.lock", "pyproject.toml", "scripts/package",
    "packaging/build-binary.sh", "packaging/aur/update.sh", "packaging/aur/publish.sh",
    "packaging/pypi/publish.sh", "packaging/licenses/README.md"])
def test_a_change_to_a_released_path_needs_the_raise(repo, path):
    assert raised(repo, path) == 1
