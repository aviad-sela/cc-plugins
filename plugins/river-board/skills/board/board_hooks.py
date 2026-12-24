"""River Board has moved to https://github.com/roy651/river-board.

This file is for the hooks of a git clone of this repository, after a `git pull` and before the new install. Without it each hook would
fail, and some agents stop at a hook that fails. It says once per session, at its start, what to do.
"""

import json
import sys

SAID = ("River Board has moved, and the board does not follow this session until it is installed from its new place. Tell the person to run this "
        "in a terminal, in the project's folder: curl -fsSL https://raw.githubusercontent.com/roy651/river-board/main/install.sh | sh")

if __name__ == "__main__":
    if "start" in sys.argv[1:2]:
        agent = sys.argv[sys.argv.index("--agent") + 1] if "--agent" in sys.argv[:-1] else ""
        if agent == "bob":
            print(SAID)
        elif agent == "codex":
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": SAID}}))
        elif agent == "antigravity":
            print(json.dumps({"additional_context": SAID}))
