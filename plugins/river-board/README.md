# River Board has moved

River Board lives at **https://github.com/roy651/river-board** now, with its whole history.

You have it already: there is nothing to do. The line you installed it with, the update dot and Claude Code's update go on from there.

To install it new, in your project's folder:

```
curl -fsSL https://raw.githubusercontent.com/roy651/river-board/main/install.sh | sh
```

What is left in this folder keeps older installs going: `install.sh` hands over to the new one, `INSTALL.md` names the new page, the update dot of older boards reads
`.claude-plugin/plugin.json` and `CHANGELOG.md`, and the two files in `skills/board` answer the hooks of a git clone of this repository.
