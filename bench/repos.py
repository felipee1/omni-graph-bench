import os
import shutil
import stat
import subprocess
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

from bench.dataset import CACHE

GIT_TIMEOUT = 300
CLONE_TIMEOUT = 1800
REPOS = CACHE / "repos"
CHECKOUTS = CACHE / "checkouts"


def git(*args: str, cwd: Path | None = None, timeout: int = GIT_TIMEOUT) -> str:
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout, check=False)
    if done.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed ({done.returncode}): {done.stderr.strip()[:500]}")
    return done.stdout


def slug(repo: str) -> str:
    return repo.replace("/", "__")


def has_commit(mirror: Path, sha: str) -> bool:
    done = subprocess.run(["git", "-C", str(mirror), "cat-file", "-e", f"{sha}^{{commit}}"],
                          capture_output=True, timeout=GIT_TIMEOUT, check=False)
    return done.returncode == 0


def mirror(repo: str, sha: str) -> Path:
    path = REPOS / f"{slug(repo)}.git"
    if not path.exists():
        partial = path.with_suffix(".partial")
        remove(partial)
        REPOS.mkdir(parents=True, exist_ok=True)
        git("clone", "--mirror", "--quiet", f"https://github.com/{repo}.git", str(partial), timeout=CLONE_TIMEOUT)
        partial.rename(path)
    if not has_commit(path, sha):
        git("-C", str(path), "remote", "update", "--prune", timeout=CLONE_TIMEOUT)
    if not has_commit(path, sha):
        raise RuntimeError(f"{repo}: base_commit {sha} not found in mirror")
    return path


def read_blob(mirror_path: Path, sha: str, path: str) -> bytes | None:
    done = subprocess.run(["git", "-C", str(mirror_path), "cat-file", "blob", f"{sha}:{path}"],
                          capture_output=True, timeout=GIT_TIMEOUT, check=False)
    return done.stdout if done.returncode == 0 else None


def blob_reader(mirror_path: Path, sha: str) -> Callable[[str], bytes | None]:
    return lambda path: read_blob(mirror_path, sha, path)


def make_writable(function: Callable[..., object], path: str, _: BaseException) -> None:
    os.chmod(path, stat.S_IWRITE)
    function(path)


def remove(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path, onexc=make_writable)


@contextmanager
def checkout(repo: str, sha: str, parent: Path | None = None) -> Iterator[Path]:
    source = mirror(repo, sha)
    # the folder name becomes OmniGraph's project name: keep it the same across commits so embed calls repeat exactly
    target = (parent or CHECKOUTS / sha[:12]) / repo.split("/")[-1]
    remove(target.parent)
    target.mkdir(parents=True)
    try:
        git("init", "--quiet", str(target))
        # a fresh repo borrowing the mirror's objects: HEAD is the only ref, so future commits are unreachable
        (target / ".git" / "objects" / "info" / "alternates").write_bytes(((source / "objects").as_posix() + "\n").encode())
        git("-C", str(target), "config", "core.longpaths", "true")
        git("-C", str(target), "config", "core.autocrlf", "false")
        git("-C", str(target), "checkout", "--quiet", "--detach", sha)
        head = git("-C", str(target), "rev-parse", "HEAD").strip()
        if head != sha:
            raise RuntimeError(f"checkout HEAD {head} != base_commit {sha}")
        yield target
    finally:
        remove(target.parent)
