# EDLC: the Enterprise Development Lifecycle

EDLC is the path a change takes from the first edit to a tagged release, together with the checks that run along that
path. A coding agent now makes most of the edits, and a person reviews and commits them, so the checks have to work for
both. This site documents those checks: the guardrails, the code patterns they enforce and the tools that run them.

## Reading the site

Run `make site` and open the address it prints, or open `index.html` in a browser straight from this folder. The site is
static HTML with no build step and no framework. Two small scripts add the light and dark switch and the
"On this page" list. The site makes no network request and works offline.

## The layout

```
edlc/
  index.html                 the home page: what EDLC is, and what a guardrail means here
  lifecycle/index.html       where each guardrail runs, from an edit to a release
  guardrails/index.html      the catalogue: each guardrail, the risk it stops, where it runs, its evidence
  patterns/index.html        the code patterns we enforce, and how each is enforced
  python/index.html          the Python rules; python/<rule>/ has a page for each, built by `make rules`
  testing/index.html         random test order, the test levels, and where tests run
  lessons/index.html         general lessons from audits of our checks
  tools/index.html           how the tools fit together
  tools/<tool>/index.html    one page per tool: miri, house-rules, ast-grep, ruff, mypy,
                             claude-code, arghos, wayfinder
  tools/house-rules/rules/   the rule catalogue, linking to each rule's generated page
  Makefile, make/            local commands: `make site` serves the site, `make lint` checks its prose
  assets/style.css           the one stylesheet
  assets/theme.js            the light and dark switch
  assets/toc.js              the "On this page" list, built from each page's headings
  assets/logo.svg            the logo in every page header
```

Every page is one folder with an `index.html`. A new page therefore never changes another page's address.

## Publishing

The site is meant for GitHub Pages, served from the root of the `main` branch. To turn it on, open the repository's
Settings, then Pages, and choose to deploy from the `main` branch and the `/ (root)` folder. After that, each push to
`main` publishes the change. The empty `.nojekyll` file at the root tells Pages to serve the files as they are instead
of running them through Jekyll.

## Contributing

[CONTRIBUTING.md](CONTRIBUTING.md) explains how to add a page, the rules for the content, the checks each page must
pass, and how the figures, stylesheet and logo work.

## License

MIT; see [LICENSE](LICENSE). The letters in the logo are drawn from Baloo 2, which is under the SIL Open Font License 1.1.
