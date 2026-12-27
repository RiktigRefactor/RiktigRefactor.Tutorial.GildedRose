"""Follows the tutorial as a reader does, in a new clone, and checks that the pages are right.

In README.md and tutorial/*.md, in order:

- a `shell` block is run;
- a `text` block after it is everything that it prints, and a `diff` block after it is a part of that;
- a `python` block is in gilded_rose.py after the commands of its `##` section, or before them if its heading is
  "Before"; it may be dedented, and have a line `...` for lines that are left out;
- a command that compares the code with `origin/solution` prints nothing;
- a `json` block is a tool call that the MCP server accepts as it is.

At the end, the reader's commits are those of the branch `solution`.

With `--package`, the reader installs that npm package of riktig-py instead of the published one. The pages show what the
published one prints, so only the code, the exit codes, and the calls of tools are checked then.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parent.parent
PUBLIC_URL = "https://github.com/RiktigRefactor/RiktigRefactor.Tutorial.GildedRose"
WORK = REPOSITORY / ".ignore" / "replay"
ORIGIN = WORK / "origin.git"
CODE = "gilded_rose.py"
DIRECTORY_ON_THE_PAGES = "/home/you/RiktigRefactor.Tutorial.GildedRose"
READER_BRANCH = "my-refactoring"
INSTALL = "npm install -g riktig-py"
FENCED_BLOCK = re.compile(r"^```(\w+)\n(.*?)^```$", re.DOTALL | re.MULTILINE)
HEADING = re.compile(r"^#+ .*$", re.MULTILINE)


def git(*arguments, directory=REPOSITORY):
    result = subprocess.run(
        ["git", "-c", "push.negotiate=false", *arguments],
        cwd=directory,
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def ref_exists(ref):
    command = ["git", "rev-parse", "--quiet", "--verify", ref]
    result = subprocess.run(command, cwd=REPOSITORY, stdout=subprocess.DEVNULL, check=False)
    return result.returncode == 0


def solution_ref():
    """The local branch if there is one, as it may be newer than the published one."""
    for ref in ("refs/heads/solution", "refs/remotes/origin/solution"):
        if ref_exists(ref):
            return ref
    return None


def create_origin():
    """Creates what the reader clones: the tracked files as they are now, and the branch solution."""
    git("init", "--quiet", "--bare", "--initial-branch=main", str(ORIGIN))
    commit = git("stash", "create") or git("rev-parse", "HEAD")
    git("push", "--quiet", str(ORIGIN), f"{commit}:refs/heads/main")
    if solution_ref():
        git("push", "--quiet", str(ORIGIN), f"{solution_ref()}:refs/heads/solution")


class Reader:
    def __init__(self, *, as_yourself):
        self.directory = WORK
        # `npm install -g` installs here, and not for the whole machine.
        npm_prefix = WORK / "npm"
        settings = {f"url.{ORIGIN.as_uri()}.insteadOf": PUBLIC_URL, "core.pager": "cat"}
        if not as_yourself:
            settings["commit.gpgSign"] = "false"
            settings["user.name"] = "Reader"
            settings["user.email"] = "reader@example.com"
        self.environment = {
            **os.environ,
            "PATH": f"{npm_prefix / 'bin'}{os.pathsep}{os.environ['PATH']}",
            "npm_config_prefix": str(npm_prefix),
            "npm_config_loglevel": "error",
            "RIKTIG_NO_UPDATE_CHECK": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
            "GIT_CONFIG_COUNT": str(len(settings)),
        }
        for index, (key, value) in enumerate(settings.items()):
            self.environment[f"GIT_CONFIG_KEY_{index}"] = key
            self.environment[f"GIT_CONFIG_VALUE_{index}"] = value

    def run(self, commands):
        """Runs the commands where the last ones ended, and returns the exit code and what they printed."""
        directory_file = WORK / "directory"
        script = f"trap 'pwd > \"{directory_file}\"' EXIT\n{commands}"
        result = subprocess.run(
            ["bash", "-e", "-c", script],
            cwd=self.directory,
            env=self.environment,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
            text=True,
        )
        self.directory = Path(directory_file.read_text().strip())
        return result.returncode, result.stdout.replace(str(self.directory), DIRECTORY_ON_THE_PAGES)

    def code(self):
        path = self.directory / CODE
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def call_mcp_tool(self, call):
        client = {"name": "replay", "version": "0"}
        start = {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": client}
        messages = [
            {"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": start},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": call},
        ]
        output = subprocess.run(
            ["riktig-py", "mcp"],
            cwd=self.directory,
            env=self.environment,
            input="".join(json.dumps(message) + "\n" for message in messages),
            stdout=subprocess.PIPE,
            text=True,
            check=True,
        ).stdout
        answers = [json.loads(line) for line in output.splitlines()]
        return next(answer for answer in answers if answer.get("id") == 1)


def holds(text, excerpt):
    """Whether the text has these lines in a row, or, where the excerpt has `...`, in this order."""
    lines = text.splitlines()
    position = 0
    for part in re.split(r"^ *\.\.\.\n", excerpt, flags=re.MULTILINE):
        wanted = part.splitlines()
        places = range(position, len(lines) - len(wanted) + 1)
        place = next((i for i in places if lines[i : i + len(wanted)] == wanted), None)
        if place is None:
            return False
        position = place + len(wanted)
    return True


def code_holds(code, excerpt):
    return any(holds(code, textwrap.indent(excerpt, " " * spaces)) for spaces in range(0, 33, 4))


class Replay:
    def __init__(self, reader, *, update, solution_exists, package):
        self.reader = reader
        self.update = update
        self.package = package
        self.solution_exists = solution_exists
        self.problems = []

    def follow(self, page):
        text = page.read_text(encoding="utf-8")
        sections = re.split(r"^(?=## )", text, flags=re.MULTILINE)
        new_text = "".join(self.follow_section(page, section) for section in sections)
        if self.update and new_text != text:
            page.write_text(new_text, encoding="utf-8")

    def follow_section(self, page, section):
        name = f"{page.relative_to(REPOSITORY)}, {section.splitlines()[0].lstrip('# ')}"
        code_before = self.reader.code()
        excerpts = []
        printed = None

        def problem(message):
            self.problems.append(f"{name}: {message}")

        def follow_block(match):
            nonlocal printed
            language, content = match.groups()
            if language == "shell":
                printed = self.run(content, problem)
            elif language == "text" and printed is not None:
                if self.update:
                    return f"```text\n{printed}```"
                if printed != content and not self.package:
                    problem(f"the output is not the one on the page:\n{printed}")
            elif language == "diff" and not self.package and not holds(printed or "", content):
                problem(f"the output does not hold this part:\n{content}\nIt is:\n{printed}")
            elif language == "python":
                heading = HEADING.findall(section[: match.start()])[-1].lstrip("# ")
                excerpts.append((heading, content))
            elif language == "json":
                answer = self.reader.call_mcp_tool(json.loads(content))
                if "result" not in answer or answer["result"].get("isError"):
                    problem(f"the MCP server answers {answer}")
            return match.group()

        new_section = FENCED_BLOCK.sub(follow_block, section)
        for heading, excerpt in excerpts:
            code = code_before if heading == "Before" else self.reader.code()
            if not code_holds(code, excerpt):
                problem(f"{CODE} does not hold the code of {heading}:\n{excerpt}")
        return new_section

    def run(self, commands, problem):
        if "origin/solution" in commands and not self.solution_exists:
            return ""
        print(textwrap.indent(commands, "    "), end="", flush=True)
        if self.package:
            commands = commands.replace(INSTALL, f"npm install -g '{self.package}'")
        exit_code, printed = self.reader.run(commands)
        if exit_code != 0 and not printed.startswith("refused ["):
            problem(f"exit code {exit_code}:\n{commands}{printed}")
        elif "origin/solution" in commands and printed:
            problem(f"the code is not that of the solution:\n{commands}{printed}")
        return printed


def commits(reader, last, package):
    """The subject and the code of each of the reader's commits, or of the same number of `solution`; with a package,
    which may write other subjects, only the code.
    """
    count = git("rev-list", "--count", f"origin/main..{READER_BRANCH}", directory=reader.directory)
    log = git("log", f"-{count}", "--format=%H %s", last, directory=reader.directory)
    result = []
    for line in log.splitlines():
        commit, subject = line.split(" ", 1)
        subject_to_compare = None if package else subject
        result.append(
            (subject_to_compare, git("rev-parse", f"{commit}:{CODE}", directory=reader.directory))
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--update", action="store_true", help="write the output into the pages")
    parser.add_argument(
        "--write-solution", action="store_true", help="make the local branch solution anew"
    )
    parser.add_argument("--package", type=Path, help="the .tgz file of a riktig-py to try")
    options = parser.parse_args()
    if options.package and (options.update or options.write_solution):
        parser.error("--package only checks: the pages and the solution are for the published one.")
    package = options.package and options.package.resolve(strict=True)
    if options.write_solution and git("status", "--porcelain"):
        sys.exit("Commit first: the branch solution starts at the last commit.")

    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir(parents=True)
    create_origin()
    solution_exists = solution_ref() is not None and not options.write_solution
    reader = Reader(as_yourself=options.write_solution)
    replay = Replay(reader, update=options.update, solution_exists=solution_exists, package=package)
    if INSTALL not in (REPOSITORY / "README.md").read_text(encoding="utf-8"):
        sys.exit(f"README.md does not say {INSTALL}, which --package replaces.")
    for page in [REPOSITORY / "README.md", *sorted((REPOSITORY / "tutorial").glob("*.md"))]:
        replay.follow(page)

    if options.write_solution:
        reader_head = f"{READER_BRANCH}:refs/heads/solution"
        git("push", "--quiet", "--force", str(REPOSITORY), reader_head, directory=reader.directory)
    elif not solution_exists:
        replay.problems.append("there is no branch solution; run ./update-solution")
    elif commits(reader, READER_BRANCH, package) != commits(reader, "origin/solution", package):
        replay.problems.append("the branch solution has other commits; run ./update-solution")

    for problem in replay.problems:
        print(f"\n[problem] {problem}")
    if replay.problems:
        sys.exit(1)
    if package:
        print("\nThe steps of the tutorial work with the package.")
    else:
        print("\nThe pages are right.")


main()
