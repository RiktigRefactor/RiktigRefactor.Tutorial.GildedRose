# Part 5: Name the branches, and run the tests

**Goal**: give each case a name, and check that nothing changed.

## Extract the branches

Each branch is about one thing now, so it can become a function.
That was not possible before: no part of the tangle held all that happens to Aged Brie.

```shell
riktig-py extract-method --file gilded_rose.py \
  --selection-pattern 'if name == "Aged Brie":\n +(.*?)\n +elif' \
  --new-name update_aged_brie --commit
riktig-py extract-method --file gilded_rose.py \
  --selection-pattern 'elif name == "Backstage[^"]*":\n +(.*?)\n +elif' \
  --new-name update_backstage_passes --commit
riktig-py extract-method --file gilded_rose.py \
  --selection-pattern 'else:\n +(if item.quality > 0:.*? - 1\n.*? - 1\n.*? - 1)' \
  --new-name update_normal_item --commit
```

```text
applied changes to 1 file(s)
applied changes to 1 file(s)
applied changes to 1 file(s)
```

Extract Method is not experimental, so it needs no `--experimental`.
You allowed nothing either, so the commits are `. r`.
Here the group in the pattern is not one word but the whole code to extract.

### After

```python
def update_quality(self):
    for item in self.items:
        name = item.name
        if name == "Aged Brie":
            update_aged_brie(item)
        elif name == "Backstage passes to a TAFKAL80ETC concert":
            update_backstage_passes(item)
        elif name == "Sulfuras, Hand of Ragnaros":
            pass
        else:
            update_normal_item(item)
```

## Run the tests

You have changed almost every line of the method, and have not run a test.
[test_gilded_rose.py](../test_gilded_rose.py) says what the method does with each kind of item, for many values, and it was written for the code that you started with.
Run it now:

```shell
python3 -m unittest --quiet
```

It ends with `OK`.

Does this mean that you never need tests?
No, but you needed them for something else than usual:

- The tool proved each step, or refused.
  That is why such steps also work in code without tests, where a tangle like this one usually is.
- What it could not prove, you decided: that names are plain strings that do not change, and that looking at the quality has no effect.
  These are three facts about `Item` that you can read in the code, instead of all the paths through the method.
- Most of the steps are experimental, so until they have earned more trust, run the tests that you have.

## What you did

| After | Tests of the name | Deepest nesting |
| --- | --- | --- |
| Start | 8 | 5 |
| Moving the code into both branches for Aged Brie | 17 | 6 |
| Lifting Aged Brie | 7 | 6 |
| Lifting Backstage passes | 5 | 4 |
| Lifting Sulfuras | 3 | 4 |
| Extracting the branches | 3 | 1 |

There are 57 commits, and none of them does more than one small thing.
Together they are three times Lift Conditional, and a new design.
Read them with `git log --oneline`, or see the whole change with `git diff origin/main`.

## Check

```shell
git diff origin/solution -- gilded_rose.py
```

It prints nothing when your code is the same as the solution.

Next: [Exercise](6-exercise.md)
