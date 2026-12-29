# Examples

Working code behind the lessons on [the EDLC site](https://miri-whl.github.io/edlc/). Each folder lets you run what a page
describes and check its numbers.

| Example | What it shows | The page | To run it |
|---|---|---|---|
| [clone-bench](clone-bench/README.md) | Which clone detectors find a copy after its names change | [Testing eight clone detectors](https://miri-whl.github.io/edlc/lessons/commonality/detector-test/) | `cd clone-bench && python run.py` |

## Adding an example

1. Make one folder here, named for what it shows.
2. Give it a `README.md` that says what question it answers, what it needs, how to run it, what we got, and what it cannot
   show.
3. Commit the results next to the code, with the date and the version of every tool. A reader can then compare their run
   with ours.
4. Keep it small and free of private details: no company, person, service, private address or local path. When the original
   code is private, rewrite it as something made up, and say so.
5. Add a row to the table above, and link the example from its page on the site. Link the page back from the README.
