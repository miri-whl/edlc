"""Fail if docs/ holds a change git has not been given. `make check-docs` builds first.

The commit hook, the push hook and CI all run it. A changed or new file means
that src/ was edited and its built page was left out of the commit.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    command = ["git", "status", "--porcelain", "--untracked-files=all", "--", "docs"]
    status = subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True).stdout
    # The second letter of a status line is the change that is not staged.
    left = [line for line in status.splitlines() if line[1] != " "]
    if left:
        sys.exit("docs/ was out of step with src/. It is built now: stage these files and try again.\n" + "\n".join(left))


if __name__ == "__main__":
    main()
