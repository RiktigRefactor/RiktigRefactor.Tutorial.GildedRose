# Part 3: Lift Backstage passes

**Goal**: do the same move again, now that you know the steps.

The `else` branch is the same kind of tangle as before, only smaller.
So we do the same inside it, for the next name.

## Introduce and move

*Lift Conditional, steps 1 and 2 of 5: **Introduce** → **Move** → Replace → Simplify → Tidy*

```shell
riktig-py introduce-empty-conditional --experimental --file gilded_rose.py \
  --selection-pattern 'else:\n +(if) name != "Backstage' \
  --condition 'name == "Backstage passes to a TAFKAL80ETC concert"' \
  --allow-custom-equality --commit
riktig-py move-statement-into-branches --experimental --file gilded_rose.py \
  --selection-pattern 'pass\n +(if) name != "Backstage' --commit
riktig-py move-statement-into-branches --experimental --file gilded_rose.py \
  --selection-pattern '^ {16}(if) name != "Sulfuras' --commit
riktig-py move-statement-into-branches --experimental --file gilded_rose.py \
  --selection-pattern '^ {16}(if) item.sell_in < 0:\n +if name' --commit
```

### Before

```python
else:
    if name != "Backstage passes to a TAFKAL80ETC concert":
        if item.quality > 0:
```

### After

```python
else:
    if name == "Backstage passes to a TAFKAL80ETC concert":
        if name != "Backstage passes to a TAFKAL80ETC concert":
            if item.quality > 0:
...
    else:
        if name != "Backstage passes to a TAFKAL80ETC concert":
            if item.quality > 0:
```

## Replace and simplify in the new branch

*Lift Conditional, steps 3 and 4 of 5: Introduce → Move → **Replace** → **Simplify** → Tidy*

Four tests of the name, four pairs of commands:

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern 'else:\n +if name == "Backstage[^"]*":.*?(name != "Backstage[^"]*")' \
  --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) False' --commit
```

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern 'else:\n +if name == "Backstage[^"]*":.*?if (name == "Backstage[^"]*")' \
  --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) True' --commit
```

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern 'else:\n +if name == "Backstage[^"]*":.*?(name != "Sulfuras[^"]*")' \
  --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) True' --commit
```

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern 'else:\n +if name == "Backstage[^"]*":.*?(name != "Backstage[^"]*")' \
  --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) False' --commit
```

### After

```python
if name == "Backstage passes to a TAFKAL80ETC concert":
    if item.quality < 50:
        item.quality = item.quality + 1
        if item.sell_in < 11:
            if item.quality < 50:
                item.quality = item.quality + 1
        if item.sell_in < 6:
            if item.quality < 50:
                item.quality = item.quality + 1
    item.sell_in = item.sell_in - 1
    if item.sell_in < 0:
        item.quality = item.quality - item.quality
else:
```

All that happens to Backstage passes is in one place.
They gain one a day, two from ten days before the concert, and three from five days before; after the concert they are worth nothing.

## Replace and simplify in the other branch

*Lift Conditional, steps 3 and 4 of 5: Introduce → Move → **Replace** → **Simplify** → Tidy*

```shell
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern 'else:\n +if (name != "Backstage[^"]*")' \
  --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) True' --commit
riktig-py replace-condition-with-known-value --experimental --file gilded_rose.py \
  --selection-pattern '(name != "Backstage[^"]*")' --allow-custom-equality --commit
riktig-py simplify-constant-condition --experimental --file gilded_rose.py \
  --selection-pattern '(if) True' --commit
```

## Tidy

*Lift Conditional, step 5 of 5: Introduce → Move → Replace → Simplify → **Tidy***

We lifted the condition to the top of the `else`, not of the method.
But an `else` that holds only an `if` is an `elif`:

```shell
riktig-py collapse-else-if --experimental --file gilded_rose.py \
  --selection-pattern '(else):\n +if name == "Backstage' --commit
```

```text
applied changes to 1 file(s)
```

### Before

```python
else:
    if name == "Backstage passes to a TAFKAL80ETC concert":
        if item.quality < 50:
```

### After

```python
elif name == "Backstage passes to a TAFKAL80ETC concert":
    if item.quality < 50:
```

**Why it is safe**: to Python, both are the same program, and the tool compares the syntax trees to be sure.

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
else:
    if item.quality > 0:
        if name != "Sulfuras":
    if name != "Sulfuras":
    if item.sell_in < 0:
        if item.quality > 0:
            if name != "Sulfuras":

5 tests of the name, conditions nested 4 deep
```

```shell
git diff origin/solution~23 -- gilded_rose.py
```

It prints nothing when your code is the same as the solution.

Next: [Part 4: Lift Sulfuras](4-lift-sulfuras.md)
