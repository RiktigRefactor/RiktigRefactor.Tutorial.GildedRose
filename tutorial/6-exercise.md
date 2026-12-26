# Part 6: Exercise

**Goal**: change the behavior, now that it is easy.

The inn has a new supplier of conjured items, which lose quality twice as fast as normal items.
In the original kata, this is the task that you start with.

Think for a moment about where you would have added this in the first version of the code.

## Add conjured items

There is no command for this one: it changes what the program does, so it is your work, and it needs a test.

1. Write a test for an item with the name "Conjured Mana Cake" in [test_gilded_rose.py](../test_gilded_rose.py), and see it fail.
   How much does it lose after its sell-by date?
   What if its quality is 1?
1. Add a branch and a function.
   Does the kata mean that one name, or every name that starts with "Conjured"?
1. Run the tests, and commit.
   Keep this commit apart from refactorings, so that a reader can see which commit changes the behavior.

Leave the class `Item` as it is; the rules of the kata do not let you change it.

## If you want more

- `item.quality - item.quality` in `update_backstage_passes` is an odd way to write 0.
  The tool has no refactoring for it.
  What would you have to know about `item.quality` to change it by hand?
- The functions still repeat `if item.quality < 50`.
  Find two pieces that are the same, extract one, and see whether the tool can help with the other: `riktig-py --help` lists the refactorings.
- Use the tool on your own code.
  Start with Rename or Extract Method, which are not experimental, and look at the preview first.

## Where to go next

- The [recipes](https://github.com/RiktigRefactor/RiktigRefactor.Spec/blob/main/refactorings/recipes.md) combine refactorings for other problems.
- [When and why to refactor](https://github.com/RiktigRefactor/RiktigRefactor.Spec/blob/main/refactorings/when-and-why.md) helps to choose one.
- [riktig-py](https://github.com/RiktigRefactor/RiktigRefactor.Python) has the documentation of the tool.
  If it refused something that it should not, or a message did not help, please [tell us](https://github.com/RiktigRefactor/RiktigRefactor.Python/issues/new/choose).
