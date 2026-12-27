# Contributing

## How the tutorial is checked

`./build-and-test` follows the tutorial as a reader does: it installs `riktig-py` under `.ignore/`, clones the repo, runs every command on the pages, and compares what happens with what the pages say.
It needs [Mise](https://mise.jdx.dev/), which gets the other tools.
CI runs it on every push and every night, against the version of `riktig-py` that the pages install.

[scripts/replay.py](scripts/replay.py) says how it reads the pages:

- A `shell` block is run.
- A `text` block after it is its whole output, and a `diff` block after it is a part of its output.
- A `python` block is code of `gilded_rose.py` after the commands of its `##` section, or before them below the heading "Before".
- A `json` block is a call to the MCP server.

It sees only files that Git knows, so `git add` a new page first.

To try the tutorial with a `riktig-py` that is not published, give its npm package: `python scripts/replay.py --package riktig-py-1.2.3.tgz`.
Only the code and the exit codes are checked then, not the texts on the pages.
RiktigRefactor.FuzzTesting does so every night with the `main` of RiktigRefactor.Python.

`./tidy-code` formats the files, and writes the real output into the `text` blocks that follow commands.
Read the difference before you commit it.

## The branch `solution`

It has one commit for each refactoring in the tutorial, made by the tool, so its history reads as the tutorial does.
When the steps change, commit them, run `./update-solution`, which makes the local branch anew, and then run `./build-and-test`.
Publish it with `git push --force-with-lease origin solution`, before the pages that need it.
The pages compare with commits such as `origin/solution~40`, so correct these numbers when the number of steps changes.

## Commit messages

Commits use [Arlo's Commit Notation](https://github.com/RefactoringCombos/ArlosCommitNotation).
Uppercase intentions mean a change that readers of the tutorial see; lowercase means that they do not.
`t` is a change of tests only, and `e` is a change of tools and CI.
