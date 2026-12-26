# RiktigRefactor.Tutorial.GildedRose

This repo is a public tutorial for people who have never used RiktigRefactor.
When asked to "build" or "test", run `./build-and-test`, and run it before each commit; [CONTRIBUTING.md](CONTRIBUTING.md) says what it checks.

- Every command and output on the pages is real: run it, and let `./tidy-code` write the output.
- If the tool gets in the way, report it in [RiktigRefactor.Python](https://github.com/RiktigRefactor/RiktigRefactor.Python); do not hide it from the reader.
- Never change `gilded_rose.py` on `main`: it is the kata's starting code, as published.
- "Before" and "After" are headings, each with a code block of its own.
- Write one sentence per line in Markdown, and `1.` for every item of a numbered list.
- Do not name the repo owner in the content.
- [TODO.md](TODO.md) holds the remaining work; delete what is done.

## Working rules

1. **Think before coding.**
   State assumptions.
   If a request is ambiguous or unclear, ask instead of guessing.
   Say when a simpler approach exists.
1. **Simplicity first.**
   Write the minimum code that solves the problem.
   No speculative features, abstractions, or configurability.
1. **Surgical changes.**
   Touch only what the request requires.
   Match the existing style.
   Remove only what your change made unused; mention other dead code without deleting it.
1. **Goal-driven execution.**
   Turn the task into a verifiable goal, such as a failing test to make pass, and loop until it is verified.
