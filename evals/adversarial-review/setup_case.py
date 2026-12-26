"""Build a throwaway git repository for one review evaluation case.

Usage:
    python setup_case.py <case-name-or-number> <destination directory>
    python setup_case.py --all <destination directory>

Each case directory holds:
    base/        the project before the change (committed on `main`)
    change/      files that replace or add to base/ (committed on a branch)
    delete.txt   optional: paths, one per line, that the change deletes
    commit.txt   the commit message for the change
    issue.md     optional: the issue text to paste when the review asks
    expected.md  what a good review must find (don't show it to the reviewer)

The result is a repository on branch `change`, one commit ahead of `main`.
Run the review there with "review this branch".
"""

import shutil
import subprocess
import sys
from pathlib import Path

CASES = Path(__file__).resolve().parent / "cases"
GIT_ID = ["-c", "user.name=eval", "-c", "user.email=eval@invalid", "-c", "core.hooksPath="]


def git(repo, *args):
    subprocess.run(["git", *GIT_ID, *args], cwd=repo, check=True, stdout=subprocess.DEVNULL)


def find_case(name):
    cases = sorted(p for p in CASES.iterdir() if p.is_dir())
    prefix = f"{int(name):02d}-" if name.isdigit() else f"{name}-"
    matches = [p for p in cases if p.name == name or p.name.startswith(prefix)]
    if len(matches) != 1:
        sys.exit(f"No single case matches {name!r}. Cases: {', '.join(p.name for p in cases)}")
    return matches[0]


def build(case, dest):
    if dest.exists() and any(dest.iterdir()):
        sys.exit(f"{dest} exists and is not empty")
    shutil.copytree(case / "base", dest, dirs_exist_ok=True)
    git(dest, "init", "-q", "-b", "main")
    git(dest, "add", "-A")
    git(dest, "commit", "-q", "-m", "Initial version")
    git(dest, "checkout", "-q", "-b", "change")

    shutil.copytree(case / "change", dest, dirs_exist_ok=True)
    deletions = case / "delete.txt"
    if deletions.exists():
        for line in deletions.read_text(encoding="utf-8").splitlines():
            if line.strip():
                (dest / line.strip()).unlink()
    git(dest, "add", "-A")
    git(dest, "commit", "-q", "-F", str(case / "commit.txt"))
    print(f"{case.name}: {dest}")
    if (case / "issue.md").exists():
        print(f"  requirements to paste when asked: {case / 'issue.md'}")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    target, dest = sys.argv[1], Path(sys.argv[2]).resolve()
    if target == "--all":
        for case in sorted(p for p in CASES.iterdir() if p.is_dir()):
            build(case, dest / case.name)
    else:
        build(find_case(target), dest)


if __name__ == "__main__":
    main()
