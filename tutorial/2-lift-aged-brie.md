# Part 2: Lift Aged Brie

**Goal**: see how Lift Conditional is made of small steps, each of them safe.

## What Lift Conditional is

Lift Conditional takes a test that is spread over nested code, and moves it to the top, once.
Below it, the code is there twice: one copy for when the test is true, and one for when it is false.
In each copy the answer is known, so every other test of it goes away, with the code that can never run.

```text
     tangled                   doubled                    simplified

 some test              if it is Aged Brie:         if it is Aged Brie:
     Aged Brie?             some test                   what happens to Aged Brie
 another test                   Aged Brie?          else:
     Aged Brie?             another test                what happens to the rest
                                Aged Brie?
                        else:
                            some test
                                Aged Brie?
                            another test
                                Aged Brie?
```

It helps because you can then read, and change, one case without thinking about the others.

By hand this is a big and risky edit.
Here it is five kinds of small steps, and you can stop after any of them with code that works:

1. **Introduce** an empty `if` for the condition.
1. **Move** the code after it into both branches.
1. **Replace** each other test of the condition with its known value.
1. **Simplify** each `if` whose condition is now `True` or `False`.
1. **Tidy** what is left over.

## Introduce

*Lift Conditional, step 1 of 5: **Introduce** → Move → Replace → Simplify → Tidy*

```shell
riktig-py introduce-empty-conditional --experimental --file gilded_rose.py \
  --selection-pattern '(if) name != "Aged Brie" and' \
  --condition 'name == "Aged Brie"' --allow-custom-equality --commit
```

```text
warning [custom-equality-assumed]: name is assumed to have the builtin equality of the literals; if it holds an object with an __eq__ or __ne__ of its own, the program may behave differently.
applied changes to 1 file(s)
```

### Before

```python
name = item.name
if name != "Aged Brie" and name != "Backstage passes to a TAFKAL80ETC concert":
    if item.quality > 0:
```

### After

```python
name = item.name
if name == "Aged Brie":
    pass
else:
    pass
if name != "Aged Brie" and name != "Backstage passes to a TAFKAL80ETC concert":
    if item.quality > 0:
```

**Why it is safe**: both branches do nothing.
Only the test itself could do something, if `name` were an object with its own `==`.
Our names are plain strings, so we allow that with `--allow-custom-equality`.
Without the option, the tool refuses with `equality-not-proven`.

## Move the first statement

*Lift Conditional, step 2 of 5: Introduce → **Move** → Replace → Simplify → Tidy*

Three `if` statements follow the new one: for the quality, for `sell_in`, and for what happens after the sell-by date.
Move the first into both branches:

```shell
riktig-py move-statement-into-branches --experimental --file gilded_rose.py \
  --selection-pattern '(if) name != "Aged Brie" and' --commit
```

```text
applied changes to 1 file(s)
```

### Before

```python
if name == "Aged Brie":
    pass
else:
    pass
if name != "Aged Brie" and name != "Backstage passes to a TAFKAL80ETC concert":
    if item.quality > 0:
        if name != "Sulfuras, Hand of Ragnaros":
            item.quality = item.quality - 1
```

### After

```python
if name == "Aged Brie":
    if name != "Aged Brie" and name != "Backstage passes to a TAFKAL80ETC concert":
        if item.quality > 0:
            if name != "Sulfuras, Hand of Ragnaros":
                item.quality = item.quality - 1
...
else:
    if name != "Aged Brie" and name != "Backstage passes to a TAFKAL80ETC concert":
        if item.quality > 0:
            if name != "Sulfuras, Hand of Ragnaros":
                item.quality = item.quality - 1
```

**Why it is safe**: exactly one of the branches runs, so the statement still runs once, at the same moment.
Here you allowed nothing, so the commit is a `. r`.

## Move the other two

*Lift Conditional, step 2 of 5: Introduce → **Move** → Replace → Simplify → Tidy*

```shell
riktig-py move-statement-into-branches --experimental --file gilded_rose.py \
  --selection-pattern '^ {12}(if) name != "Sulfuras' --commit
riktig-py move-statement-into-branches --experimental --file gilded_rose.py \
  --selection-pattern '^ {12}(if) item.sell_in < 0' --commit
```

`^ {12}` is the start of a line and twelve spaces, which tells this `if` from the more deeply nested ones.

Now look at the conditions again:

```shell
python3 scripts/condition_map.py
```

```text
if name == "Aged Brie":
    if name != "Aged Brie" and name != "Backstage passes":
        if item.quality > 0:
            if name != "Sulfuras":
    else:
        if item.quality < 50:
            if name == "Backstage passes":
                if item.sell_in < 11:
                    if item.quality < 50:
                if item.sell_in < 6:
                    if item.quality < 50:
    if name != "Sulfuras":
    if item.sell_in < 0:
        if name != "Aged Brie":
            if name != "Backstage passes":
                if item.quality > 0:
                    if name != "Sulfuras":
            else:
        else:
            if item.quality < 50:
else:
    if name != "Aged Brie" and name != "Backstage passes":
        if item.quality > 0:
            if name != "Sulfuras":
    else:
        if item.quality < 50:
            if name == "Backstage passes":
                if item.sell_in < 11:
                    if item.quality < 50:
                if item.sell_in < 6:
                    if item.quality < 50:
    if name != "Sulfuras":
    if item.sell_in < 0:
        if name != "Aged Brie":
            if name != "Backstage passes":
                if item.quality > 0:
                    if name != "Sulfuras":
            else:
        else:
            if item.quality < 50:

17 tests of the name, conditions nested 6 deep
```

It has become worse: there are more than twice as many tests of the name as before.
That is normal in the middle of a bigger move.
But everything about Aged Brie is now in the first branch, and there we know the answers.

## Replace the first test

*Lift Conditional, step 3 of 5: Introduce → Move → **Replace** → Simplify → Tidy*

The first test in the first branch is `name != "Aged Brie" and ...`.
In the branch for Aged Brie, that is `False`:

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern 'if name == "Aged Brie":.*?(name != "Aged Brie" and name != "Backstage[^"]*")' \
  --allow-custom-equality --commit
```

```text
warning [custom-equality-assumed]: name is assumed to have the builtin equality of the literals; if it holds an object with an __eq__ or __ne__ of its own, the program may behave differently.
applied changes to 1 file(s)
```

The pattern starts at the branch that we mean, and `.*?` goes on from there to the first place that fits.

### Before

```python
if name == "Aged Brie":
    if name != "Aged Brie" and name != "Backstage passes to a TAFKAL80ETC concert":
        if item.quality > 0:
```

### After

```python
if name == "Aged Brie":
    if False:
        if item.quality > 0:
```

**Why it is safe**: the tool finds the `if` around the test, and checks that nothing assigns `name` between the two.
If the outer test did not decide the inner one, it would refuse.

## Simplify it away

*Lift Conditional, step 4 of 5: Introduce → Move → Replace → **Simplify** → Tidy*

```shell
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) False' --commit
```

```text
applied changes to 1 file(s)
```

### Before

```python
if name == "Aged Brie":
    if False:
        if item.quality > 0:
            if name != "Sulfuras, Hand of Ragnaros":
                item.quality = item.quality - 1
    else:
        if item.quality < 50:
            item.quality = item.quality + 1
```

### After

```python
if name == "Aged Brie":
    if item.quality < 50:
        item.quality = item.quality + 1
```

**Why it is safe**: the code below `if False:` can never run, so only the `else` stays.

This pair of steps is where the big move pays off: one test and all that it guarded are gone.

## The rest of the branch

*Lift Conditional, steps 3 and 4 of 5: Introduce → Move → **Replace** → **Simplify** → Tidy*

Do the same with the three other tests of the name in this branch.
An item that is Aged Brie is not a Backstage pass:

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern 'if name == "Aged Brie":.*?(name == "Backstage[^"]*")' \
  --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) False' --commit
```

It is not Sulfuras, so here the answer is `True`:

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern 'if name == "Aged Brie":.*?(name != "Sulfuras[^"]*")' \
  --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) True' --commit
```

And it is Aged Brie:

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern 'if name == "Aged Brie":.*?(name != "Aged Brie")' \
  --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) False' --commit
```

### Before

```python
if name == "Aged Brie":
    if item.quality < 50:
        item.quality = item.quality + 1
        if name == "Backstage passes to a TAFKAL80ETC concert":
            if item.sell_in < 11:
                if item.quality < 50:
                    item.quality = item.quality + 1
            if item.sell_in < 6:
                if item.quality < 50:
                    item.quality = item.quality + 1
    if name != "Sulfuras, Hand of Ragnaros":
        item.sell_in = item.sell_in - 1
    if item.sell_in < 0:
        if name != "Aged Brie":
            if name != "Backstage passes to a TAFKAL80ETC concert":
                if item.quality > 0:
                    if name != "Sulfuras, Hand of Ragnaros":
                        item.quality = item.quality - 1
            else:
                item.quality = item.quality - item.quality
        else:
            if item.quality < 50:
                item.quality = item.quality + 1
else:
```

### After

```python
if name == "Aged Brie":
    if item.quality < 50:
        item.quality = item.quality + 1
    item.sell_in = item.sell_in - 1
    if item.sell_in < 0:
        if item.quality < 50:
            item.quality = item.quality + 1
else:
```

This is all that happens to Aged Brie.
It answers the question from the start: after its sell-by date it gains two a day, up to 50.

## The other branch

*Lift Conditional, steps 3 and 4 of 5: Introduce → Move → **Replace** → **Simplify** → Tidy*

In the `else` branch we know that the item is not Aged Brie, which decides two tests.
The first is a part of an `and`:

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern '(name != "Aged Brie") and' --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) True' --commit
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern '(name != "Aged Brie")' --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) True' --commit
```

### Before

```python
else:
    if name != "Aged Brie" and name != "Backstage passes to a TAFKAL80ETC concert":
        if item.quality > 0:
```

### After

```python
else:
    if name != "Backstage passes to a TAFKAL80ETC concert":
        if item.quality > 0:
```

There is nothing to tidy this time, so the lift is done.

## Check

```shell
python3 scripts/condition_map.py
```

```text
if name == "Aged Brie":
    if item.quality < 50:
    if item.sell_in < 0:
        if item.quality < 50:
else:
    if name != "Backstage passes":
        if item.quality > 0:
            if name != "Sulfuras":
    else:
        if item.quality < 50:
            if name == "Backstage passes":
                if item.sell_in < 11:
                    if item.quality < 50:
                if item.sell_in < 6:
                    if item.quality < 50:
    if name != "Sulfuras":
    if item.sell_in < 0:
        if name != "Backstage passes":
            if item.quality > 0:
                if name != "Sulfuras":
        else:

7 tests of the name, conditions nested 6 deep
```

Aged Brie is tested once, at the top, and its branch does not test the name at all.

```shell
git diff origin/solution~40 -- gilded_rose.py
```

It prints nothing when your code is the same as the solution.
To see the whole move as a list of steps, run `git log --oneline`.

Next: [Part 3: Lift Backstage passes](3-lift-backstage-passes.md)
