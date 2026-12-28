# EDLC: the Enterprise Development Lifecycle

EDLC is our play on SDLC, the software development lifecycle, and ADLC, the agent development lifecycle. ADLC usually
means building AI agents. EDLC is about building enterprise software with them: a coding agent makes most of the edits,
and a person reviews and commits them.

Agentic coding is a loop, and the loop is only as good as the checks in it. This site goes into the detail of those
checks, from the first edit to a tagged release: the guardrails, the code patterns they enforce and the tools that run
them.

## Reading the site

Run `make site` and open the address it prints, or open `docs/index.html` in a browser. The site is
static HTML with no build step and no framework. Two small scripts add the light and dark switch and the
"On this page" list. The site makes no network request and works offline.

## The layout

```
edlc/
  docs/                        the site; the paths below are inside it
    index.html                 the home page: what EDLC is, and what a guardrail means here
    lifecycle/index.html       where each guardrail runs, from an edit to a release
    guardrails/index.html      the catalogue: each guardrail, the risk it stops, where it runs, its evidence
    skills/index.html          the skills our agents use and where each came from; skills/falsify/ explains /falsify
    skills/sharing/index.html  a proposal for one team set of skills
    mcp/index.html             the MCP servers our agents use, and the plan for trying Serena
    testing/index.html         random test order, the test levels, and where tests run
    lessons/index.html         general lessons from audits of our checks
    tools/index.html           how the tools fit together
    tools/<tool>/index.html    one page per tool: miri, house-rules, ast-grep, ruff, mypy,
                               claude-code, arghos, wayfinder
    tools/house-rules/python/  the Python rules, with a page for each in <rule>/, built by `make rules`
    tools/house-rules/patterns/  the code patterns we enforce, and how each is enforced
    assets/style.css           the one stylesheet
    assets/theme.js            the light and dark switch
    assets/toc.js              the "On this page" list, built from each page's headings
    assets/logo.svg            the logo in every page header
  Makefile, make/              local commands: `make site` serves the site, `make lint` checks its prose
  scripts/python_rules.py      builds the Python rule pages for `make rules`
```

Only `docs/` is meant to be published. Every page is one folder with an `index.html`. A new page therefore never changes
another page's address.

## Publishing

The site is meant for GitHub Pages, served from the `docs/` folder of the `main` branch. To turn it on, open the
repository's Settings, then Pages, and choose to deploy from the `main` branch and the `/docs` folder. After that, each
push to `main` publishes the change. The empty `docs/.nojekyll` file tells Pages to serve the files as they are instead
of running them through Jekyll.

## Contributing

[CONTRIBUTING.md](CONTRIBUTING.md) explains how to add a page, the rules for the content, the checks each page must
pass, and how the figures, stylesheet and logo work.

## Contact

Questions, corrections or ideas? Reach out at [miri@patitur.com](mailto:miri@patitur.com).

## License

MIT; see [LICENSE](LICENSE). The letters in the logo are drawn from Baloo 2, which is under the SIL Open Font License 1.1.
