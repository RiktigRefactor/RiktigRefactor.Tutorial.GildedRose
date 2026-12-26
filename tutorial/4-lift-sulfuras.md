# Part 4: Lift Sulfuras

**Goal**: let an AI agent do the move, or do it yourself.

You have typed the same steps twice, and one lift is left.
An AI agent can take it over.
What you get is as safe as before, because the agent does not edit the code: it chooses the refactorings, and the tool makes them or refuses.

Choose one of the two ways below, and then go on to [Check](#check).

## With an AI agent

An agent can use the tool in two ways.

- **As a skill**, which tells the agent to run the same commands as you did.
  Run `riktig-py install`, and give what it prints to your agent.
- **Over MCP**, the Model Context Protocol, where each refactoring is a tool that the agent can call.
  For Claude Code, run `claude mcp add riktig-py -- riktig-py mcp`.
  Other agents have a setting for an MCP server: the command is `riktig-py` and its argument is `mcp`.

Then start the agent in this directory, and ask, for example:

> Use riktig-py to lift the condition `name == "Sulfuras, Hand of Ragnaros"` to the top of the last `else` in `update_quality`, in the same steps as for "Backstage passes" in `git log`.
> In the end it is an `elif`, and nothing else tests for Sulfuras.
> Commit every refactoring on its own, with the message that the tool suggests.
> You may use the experimental refactorings, and allow custom equality and fewer evaluations.
> Do not edit the code by hand; if the tool refuses and you see no way on, stop and tell me.

The last two sentences matter.
The `allow` options are for you to decide, as in Part 1, so say which ones the agent may use.
And an agent that is refused could be tempted to make the change by hand, which nothing would check.

Over MCP, the agent's first call of the tool `introduce_empty_conditional` could be this one.
It has no `"apply": true`, so it is a preview:

```json
{
  "name": "introduce_empty_conditional",
  "arguments": {
    "workspace": ".",
    "location": {
      "file": "gilded_rose.py",
      "selectionPattern": "else:\n +(if) item.quality > 0"
    },
    "options": {
      "condition": "name == \"Sulfuras, Hand of Ragnaros\"",
      "experimental": true,
      "allowCustomEquality": true
    }
  }
}
```

Read what the agent did as you would read a colleague's work: `git log` has the steps, and the commits with `! r` name what you allowed.

## Or by yourself: introduce and move

*Lift Conditional, steps 1 and 2 of 5: **Introduce** → **Move** → Replace → Simplify → Tidy*

```shell
riktig-py introduce-empty-conditional --experimental --file gilded_rose.py \
  --selection-pattern 'else:\n +(if) item.quality > 0' \
  --condition 'name == "Sulfuras, Hand of Ragnaros"' \
  --allow-custom-equality --commit
riktig-py move-statement-into-branches --experimental --file gilded_rose.py \
  --selection-pattern 'pass\n +(if) item.quality > 0' --commit
riktig-py move-statement-into-branches --experimental --file gilded_rose.py \
  --selection-pattern '^ {16}(if) name != "Sulfuras' --commit
riktig-py move-statement-into-branches --experimental --file gilded_rose.py \
  --selection-pattern '^ {16}(if) item.sell_in < 0:\n +if item.quality > 0' --commit
```

## Replace and simplify in the new branch

*Lift Conditional, steps 3 and 4 of 5: Introduce → Move → **Replace** → **Simplify** → Tidy*

The new branch tests for Sulfuras three times.
Each time the next one is the first that is left, so the commands are the same:

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern 'if name == "Sulfuras[^"]*":.*?(name != "Sulfuras[^"]*")' \
  --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) False' --commit
```

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern 'if name == "Sulfuras[^"]*":.*?(name != "Sulfuras[^"]*")' \
  --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) False' --commit
```

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern 'if name == "Sulfuras[^"]*":.*?(name != "Sulfuras[^"]*")' \
  --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) False' --commit
```

### Before

```python
if name == "Sulfuras, Hand of Ragnaros":
    if item.quality > 0:
        if name != "Sulfuras, Hand of Ragnaros":
            item.quality = item.quality - 1
    if name != "Sulfuras, Hand of Ragnaros":
        item.sell_in = item.sell_in - 1
    if item.sell_in < 0:
        if item.quality > 0:
            if name != "Sulfuras, Hand of Ragnaros":
                item.quality = item.quality - 1
else:
```

### After

```python
if name == "Sulfuras, Hand of Ragnaros":
    if item.quality > 0:
        pass
    if item.sell_in < 0:
        if item.quality > 0:
            pass
else:
```

The code does nothing for Sulfuras, whatever its quality is.
That was always so, but you could not see it.

## Replace and simplify in the other branch

*Lift Conditional, steps 3 and 4 of 5: Introduce → Move → **Replace** → **Simplify** → Tidy*

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern 'else:.*?(name != "Sulfuras[^"]*")' --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) True' --commit
```

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern 'else:.*?(name != "Sulfuras[^"]*")' --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) True' --commit
```

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern 'else:.*?(name != "Sulfuras[^"]*")' --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) True' --commit
```

## Tidy

*Lift Conditional, step 5 of 5: Introduce → Move → Replace → Simplify → **Tidy***

Remove the conditions that decide nothing, from the inside out, and make the last `else` an `elif`:

```shell
riktig-py remove-empty-conditional --experimental --file gilded_rose.py \
  --selection-pattern '(if) item.quality > 0:\n +pass\n +if' \
  --allow-fewer-evaluations --commit
riktig-py remove-empty-conditional --experimental --file gilded_rose.py \
  --selection-pattern '(if) item.quality > 0:\n +pass' \
  --allow-fewer-evaluations --commit
riktig-py remove-empty-conditional --experimental --file gilded_rose.py \
  --selection-pattern '(if) item.sell_in < 0:\n +pass' \
  --allow-fewer-evaluations --commit
riktig-py collapse-else-if --experimental --file gilded_rose.py \
  --selection-pattern '(else):\n +if name == "Sulfuras' --commit
```

### Before

```python
else:
    if name == "Sulfuras, Hand of Ragnaros":
        if item.quality > 0:
            pass
        if item.sell_in < 0:
            if item.quality > 0:
                pass
    else:
```

### After

```python
elif name == "Sulfuras, Hand of Ragnaros":
    pass
else:
    if item.quality > 0:
        item.quality = item.quality - 1
    item.sell_in = item.sell_in - 1
    if item.sell_in < 0:
        if item.quality > 0:
            item.quality = item.quality - 1
```

The option is needed because `item.quality > 0` is not tested any more for Sulfuras.
To the tool, reading an attribute or comparing it could run code or raise; we know that the quality is a plain number.

## Check

```shell
python3 scripts/condition_map.py
```

```text
if name == "Aged Brie":
    if item.quality < 50:
    if item.sell_in < 0:
        if item.quality < 50:
elif name == "Backstage passes":
    if item.quality < 50:
        if item.sell_in < 11:
            if item.quality < 50:
        if item.sell_in < 6:
            if item.quality < 50:
    if item.sell_in < 0:
elif name == "Sulfuras":
else:
    if item.quality > 0:
    if item.sell_in < 0:
        if item.quality > 0:

3 tests of the name, conditions nested 4 deep
```

```shell
git diff origin/solution~3 -- gilded_rose.py
```

It prints nothing when your code is the same as the solution, whatever steps you or your agent took.

Next: [Part 5: Name the branches, and run the tests](5-name-and-test.md)
