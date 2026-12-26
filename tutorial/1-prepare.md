# Part 1: Prepare

**Goal**: learn how to preview, apply and commit a refactoring, and what to do when the tool refuses.

## See the tangle

A small script of this repo prints only the conditions of the method:

```shell
python3 scripts/condition_map.py
```

```text
if item.name != "Aged Brie" and item.name != "Backstage passes":
    if item.quality > 0:
        if item.name != "Sulfuras":
else:
    if item.quality < 50:
        if item.name == "Backstage passes":
            if item.sell_in < 11:
                if item.quality < 50:
            if item.sell_in < 6:
                if item.quality < 50:
if item.name != "Sulfuras":
if item.sell_in < 0:
    if item.name != "Aged Brie":
        if item.name != "Backstage passes":
            if item.quality > 0:
                if item.name != "Sulfuras":
        else:
    else:
        if item.quality < 50:

8 tests of the name, conditions nested 5 deep
```

Look at how often the name is tested, and at how many depths.
We want each name to be tested once, at the top.
That move is called *Lift Conditional*, and Part 2 explains it.

## The first refusal

Lift Conditional starts with a new, empty `if` at the top.
Ask for it:

```shell
riktig-py introduce-empty-conditional --file gilded_rose.py \
  --selection-pattern '(if) item.name != "Aged Brie" and' \
  --condition 'item.name == "Aged Brie"'
```

```text
refused [experimental-refactoring]: introduce-empty-conditional is experimental: it might change behavior in cases that nobody has found yet.
  suggestion: To run it anyway, set the option experimental (--experimental), and check its result.
```

The tool refused, and changed nothing.

An *experimental* refactoring has the same goal as the others, to preserve behavior or refuse, but it has not been tested enough to earn your trust.
It might change behavior in a case that nobody has found yet.
So you have to opt in with `--experimental`, and on your own code you should review the result and run your tests.
Most refactorings in this tutorial are experimental; the ones in Part 5 are not.

`--selection-pattern` says where: it is a regular expression that must match one place in the file, and the group in parentheses is the target.
Here that is the `if`, and the text after it says which `if` we mean.

## The second refusal

Opt in, and ask again:

```shell
riktig-py introduce-empty-conditional --experimental --file gilded_rose.py \
  --selection-pattern '(if) item.name != "Aged Brie" and' \
  --condition 'item.name == "Aged Brie"'
```

```text
refused [condition-not-supported]: The condition is not made only of `name == literal` and `name != literal` (an int, bool, str, or None), `name is None`, `name is not None`, and `name`, with `not`, `and`, and `or`. Anything else may run code, raise, or give another result the next time.
  suggestion: For an attribute or another expression, make every condition read one local first, with Extract Variable.
```

This refusal is about the code.
To the tool, `item.name` could be a property that runs any code, or it could change between two tests.
The suggestion says what to do first: Extract Variable, so that every condition reads one local variable.

This is the usual way on from a refusal: read the suggestion, and do another refactoring first.

## The third refusal

Do what it says.
`--all` replaces every `item.name` in the method:

```shell
riktig-py extract-variable --experimental --file gilded_rose.py \
  --selection-pattern 'if (item\.name) != "Aged Brie" and' \
  --new-name name --all
```

```text
refused [expression-not-stable] (gilded_rose.py:10:16): Additional occurrences are replaced for a literal (a number, string, bytes, True, False, None, ..., or a tuple of these) or a name that nothing can rebind; anything else may give another value or object each time it is evaluated, which allowFewerEvaluations accepts.
  suggestion: To have one place to change the expression, make it a function that each occurrence calls with the values of that moment: `riktig-py extract-iife --workspace /home/you/RiktigRefactor.Tutorial.GildedRose --file gilded_rose.py --range 10:16-10:25 --new-name name --all`
```

Refused again.
The method reads `item.name` in eight places, and afterwards it would read it once for each item.
If the name changed in between, the result would be different, and the tool cannot prove that it does not.
You can ask for more about any refusal:

```shell
riktig-py explain-refusal expression-not-stable
```

```text
expression-not-stable

Extract Variable with additional occurrences, or all of them: the selection is not a literal, a name that nothing can rebind, or a lambda that is called at once everywhere, and `allowFewerEvaluations` is not given; or, also with that option, the function assigns or deletes a variable that the expression reads, where that can run between the first occurrence and the last; with `allOccurrences`, also when it visibly changes an object that the expression reads there, as `prices[0] = 0` or `prices.append(1)` does for `sum(prices)`.

What to do:
- Give each occurrence a call of one function, which is evaluated with the values of that moment: `extract-iife --all --new-name NAME`.
- Replace one occurrence only.
- After asking the user, `allowFewerEvaluations` changes how often it is evaluated.
```

Now it is your turn to think, because you may know something that the tool cannot prove:

- The suggestion, a function that reads the name each time, would be safe, but we want a variable.
- The method assigns `item.quality` and `item.sell_in`, but never `item.name`.
- `Item` is a plain class, at the end of the file, and its `name` is a plain attribute.

So the name cannot change while the method works on an item, and reading it once is fine.
An `--allow-...` option tells the tool to accept exactly this one risk: `allowFewerEvaluations` in the text is `--allow-fewer-evaluations` on the command line.
Everything else is still checked.

If you were not sure, you would stop here.
Do not make the change by hand instead: it has the same risk, and nobody checks the rest.

## Preview

```shell
riktig-py extract-variable --experimental --file gilded_rose.py \
  --selection-pattern 'if (item\.name) != "Aged Brie" and' \
  --new-name name --all --allow-fewer-evaluations
```

The output is a diff, which starts like this:

```diff
all 8 occurrences in the function
warning [fewer-evaluations]: The expression is now evaluated once where it was evaluated at each occurrence, so the program can behave differently.
--- a/gilded_rose.py
+++ b/gilded_rose.py
@@ -7,27 +7,28 @@
 
     def update_quality(self):
         for item in self.items:
-            if item.name != "Aged Brie" and item.name != "Backstage passes to a TAFKAL80ETC concert":
+            name = item.name
+            if name != "Aged Brie" and name != "Backstage passes to a TAFKAL80ETC concert":
```

Without another option, the tool only shows what it would do, and the file is as it was.

## Apply and commit

`--apply` writes the change to the file.
`--commit` does that too, and commits it.
Run the same command with `--commit`:

```shell
riktig-py extract-variable --experimental --file gilded_rose.py \
  --selection-pattern 'if (item\.name) != "Aged Brie" and' \
  --new-name name --all --allow-fewer-evaluations --commit
```

```text
all 8 occurrences in the function
warning [fewer-evaluations]: The expression is now evaluated once where it was evaluated at each occurrence, so the program can behave differently.
applied changes to 1 file(s)
```

### Before

```python
if item.name != "Aged Brie" and item.name != "Backstage passes to a TAFKAL80ETC concert":
    if item.quality > 0:
        if item.name != "Sulfuras, Hand of Ragnaros":
            item.quality = item.quality - 1
```

### After

```python
name = item.name
if name != "Aged Brie" and name != "Backstage passes to a TAFKAL80ETC concert":
    if item.quality > 0:
        if name != "Sulfuras, Hand of Ragnaros":
            item.quality = item.quality - 1
```

## Read the commit

The tool also wrote the commit message:

```shell
git log -1 --format=%B
```

```text
! r Extract Variable `name` in `GildedRose.update_quality`

Extract Variable across 1 file(s) (9 edit(s)).
Behavior may change: relied on allowFewerEvaluations; warned fewer-evaluations.

Refactor: extract-variable python gilded_rose.py:10:16-10:25 {"allOccurrences":true,"allowFewerEvaluations":true,"newName":"name"}
Refactor-Tool: riktig-py 0.2.1

```

The first characters are [Arlo's Commit Notation](https://github.com/RefactoringCombos/ArlosCommitNotation).
`. r` is a refactoring that relies on nothing but the tool.
`! r` is one that also relies on something that you allowed, and the message says what.
So a reviewer knows which commits to think about, and about what.

## Check

Compare your code with the solution:

```shell
git diff origin/solution~56 -- gilded_rose.py
```

It prints nothing when they are the same.

Next: [Part 2: Lift Aged Brie](2-lift-aged-brie.md)
