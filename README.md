# Refactoring the Gilded Rose with RiktigRefactor

In this tutorial you turn a famous tangle of nested conditions into four short branches, without editing the code by hand.
Every change is a small refactoring that [riktig-py](https://github.com/RiktigRefactor/RiktigRefactor.Python) makes for you, and it either preserves behavior or is refused.

You need to know Python, but nothing about RiktigRefactor.
Plan 30 to 45 minutes.

You will learn:

- how to preview, apply and commit a refactoring;
- what a refusal looks like, and what to do then;
- what *Lift Conditional* is, why it helps, and how small steps add up to it;
- why the steps do not need tests, and what you have to know instead;
- how to let an AI agent do the same.

## Install

You need [Node.js](https://nodejs.org/) 22 or later, Python 3.9 or later, and Git.
The commands are for a Unix shell; on Windows, use Git Bash, and `python` where the pages say `python3`.

```shell
npm install -g https://github.com/RiktigRefactor/RiktigRefactor.Python/archive/refs/heads/main.tar.gz
```

This installs the newest code from GitHub.
The usual way is `npm install -g riktig-py`, but the released version 0.2.0 does not have all the refactorings of this tutorial yet.

Then clone this repo, and make a branch for your work:

```shell
git clone https://github.com/RiktigRefactor/RiktigRefactor.Tutorial.GildedRose
cd RiktigRefactor.Tutorial.GildedRose
git switch -c my-refactoring
```

The refactorings commit to your clone, so Git must know your name and email address.

## The starting code

An inn updates the quality of its goods every day, and [gilded_rose.py](gilded_rose.py) has the rules:

- Most goods lose quality, and lose it faster after their sell-by date.
- "Aged Brie" gets better with age.
- "Backstage passes" get better faster and faster, and are worth nothing after the concert.
- "Sulfuras" never changes.

You cannot see these rules in the code.
What happens to one kind of item is spread over the whole method, because the name is tested again and again, at different depths, and mixed with other tests:

```python
            if item.name != "Aged Brie" and item.name != "Backstage passes to a TAFKAL80ETC concert":
                if item.quality > 0:
                    if item.name != "Sulfuras, Hand of Ragnaros":
                        item.quality = item.quality - 1
            else:
                if item.quality < 50:
                    item.quality = item.quality + 1
                    if item.name == "Backstage passes to a TAFKAL80ETC concert":
```

Try to answer this from the code alone: what happens to Aged Brie after its sell-by date?
At the end, the answer is in one place.

## The parts

1. [Prepare](tutorial/1-prepare.md): your first refactoring, and your first refusal.
1. [Lift Aged Brie](tutorial/2-lift-aged-brie.md): Lift Conditional, one step at a time.
1. [Lift Backstage passes](tutorial/3-lift-backstage-passes.md): the same move again, faster.
1. [Lift Sulfuras](tutorial/4-lift-sulfuras.md): the same move, by an AI agent or by you.
1. [Name the branches, and run the tests](tutorial/5-name-and-test.md).
1. [Exercise](tutorial/6-exercise.md): add a new kind of item.

The branch [`solution`](https://github.com/RiktigRefactor/RiktigRefactor.Tutorial.GildedRose/commits/solution) has one commit for each step, made by the tool.
Each part ends with a command that compares your code with it.

The repo has tests, but do not run them before Part 5: there they show that nothing changed.

## Credits

The code is from the Python version of the [Gilded Rose Refactoring Kata](https://github.com/emilybache/GildedRose-Refactoring-Kata) by Emily Bache, under the [MIT license](LICENSE-GildedRose-Refactoring-Kata.txt).
Terry Hughes [created the kata](https://github.com/NotMyself/GildedRose), and Bobby Johnson described it in [Refactor This: The Gilded Rose Kata](https://web.archive.org/web/20240525015111/https://iamnotmyself.com/refactor-this-the-gilded-rose-kata/).
Emily Bache shows Lift Conditional with this kata, which gave us the idea for the tutorial.
None of them made or endorsed this tutorial.

Everything else is under the [MIT license](LICENSE).
To change the tutorial, see [CONTRIBUTING.md](CONTRIBUTING.md).
