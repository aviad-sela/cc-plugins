"""River Board has moved to https://github.com/roy651/river-board.

This file is for a git clone of this repository that Codex or IBM Bob ran River Board from. The update dot of such a board names two
commands: `git pull`, then `board.py init --agent <name> --yes`. The second one comes here, and installs River Board from its new place,
which moves the agent's hooks along. Any other command says what to do.
"""

import subprocess
import sys
from pathlib import Path

INSTALLER = Path(__file__).resolve().parents[2] / "install.sh"
LINE = "curl -fsSL https://raw.githubusercontent.com/roy651/river-board/main/install.sh | sh"


def main():
    given = sys.argv[1:]
    if "init" not in given or "--undo" in given:
        print("River Board has moved. Run this in a terminal, in your project's folder: " + LINE, file=sys.stderr)
        return 1
    options = [word for word in given[given.index("init") + 1:] if word != "all"]
    if options[-1:] == ["--agent"] or "--agent --yes" in " ".join(options):  # "--agent all" is the installer's default
        options.remove("--agent")
    if "antigravity" not in options:  # its part goes in a project; for the others the home folder means: install, and open no board here
        options += ["--folder", str(Path.home())]
    return subprocess.run(["sh", str(INSTALLER), *options, *([] if "--yes" in options else ["--dry-run"])]).returncode


if __name__ == "__main__":
    sys.exit(main())
