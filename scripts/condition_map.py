"""Prints only the conditions of update_quality, to show how they are nested."""

import ast
from pathlib import Path

SOURCE = Path("gilded_rose.py").read_text(encoding="utf-8")
SHORT_NAMES = {
    "Backstage passes to a TAFKAL80ETC concert": "Backstage passes",
    "Sulfuras, Hand of Ragnaros": "Sulfuras",
}


def find_update_quality():
    for node in ast.walk(ast.parse(SOURCE)):
        if isinstance(node, ast.FunctionDef) and node.name == "update_quality":
            return node
    raise SystemExit("gilded_rose.py has no update_quality")


def is_test_of_the_name(node):
    return isinstance(node, ast.Compare) and ast.unparse(node.left) in (
        "name",
        "item.name",
    )


def main():
    function = find_update_quality()
    lines = SOURCE.splitlines()[function.lineno : function.end_lineno]
    headers = [line for line in lines if line.lstrip().startswith(("if ", "elif ", "else:"))]
    indentation = min(len(line) - len(line.lstrip()) for line in headers)
    deepest = 0
    for line in headers:
        for name, short_name in SHORT_NAMES.items():
            line = line.replace(name, short_name)
        print(line[indentation:])
        deepest = max(deepest, (len(line) - len(line.lstrip()) - indentation) // 4 + 1)
    tests_of_the_name = sum(is_test_of_the_name(node) for node in ast.walk(function))
    print()
    print(f"{tests_of_the_name} tests of the name, conditions nested {deepest} deep")


main()
