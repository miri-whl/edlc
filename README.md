# EDLC: the Enterprise Development Lifecycle

EDLC is our play on SDLC, the software development lifecycle, and ADLC, the agent development lifecycle. ADLC usually
means building AI agents. EDLC is about building enterprise software with them: a coding agent makes most of the edits,
and a person reviews and commits them.

Agentic coding is a loop, and the loop is only as good as the checks in it. This site goes into the detail of those
checks, from the first edit to a tagged release: the guardrails, the code patterns they enforce and the tools that run
them.

## Reading the site

Read it at **<https://miri-whl.github.io/edlc/>**.

To read it on your own machine, run `make site` and open the address it prints, or open `docs/index.html` in a browser.
The site is static HTML with no framework. Two small scripts add the light and dark switch and the "On this page" list.
The site works offline. The live site can count visits with Google Analytics, and only after a reader allows it. The
measurement ID is in `src/site.toml`; while it is empty, the site makes no request to anyone else.

## The layout

```
edlc/
  src/                         what we edit
    site.toml                  the sidebar, the contact address and the analytics ID
    changes.toml               the changelog, which also places the pills
    templates/base.html        the frame around every page: head, sidebar, breadcrumbs, footer
    templates/macros.html      small pieces the pages repeat
    pages/                     each page's own content in Markdown, in one folder per page
    static/                    the stylesheet, the scripts and the logo, copied as they are
  docs/                        the finished site, built from src/; never edit it by hand
  examples/                    code behind the lessons that you can run, one folder each, with its results
  scripts/build.py             renders src/ into docs/ with Jinja and Markdown, for `make build`
  scripts/check_docs.py        fails when docs/ is out of step with src/, for the hooks and CI
  scripts/check_links.py       checks every link inside the site, for `make links`
  scripts/python_rules.py      writes the Python rule pages from a house-rules release, for `make rules`
  .pre-commit-config.yaml      the commit and push hooks, for `make hooks`
  .github/workflows/site.yml   the build and link checks in CI
  .github/                     also the issue forms and the pull request template
  Makefile, make/              local commands; `make` lists them
```

After a change in `src/`, run `make build` and commit `src/` and `docs/` together. The first run makes a `.venv` folder
with Jinja and a Markdown library in it, and needs Python 3.11 or newer.

Run `make hooks` once in each clone. A commit then stops when `docs/` does not match `src/`, and a push also checks the
links and the prose. The prose checks need arghos, which is not public yet, and are skipped without it. CI repeats the
build and link checks on every pull request, in case a hook was skipped.

Only `docs/` is meant to be published. Every page is one folder with an `index.html`. A new page therefore never changes
another page's address.

## Publishing

GitHub Pages serves the `docs/` folder of the `main` branch at <https://miri-whl.github.io/edlc/>. Each push to `main`
publishes the change, usually within a few minutes. The empty `docs/.nojekyll` file tells Pages to serve the files as
they are instead of running them through Jekyll.

## Contributing

EDLC is open source, and help is welcome: a mistake you found, a lesson from your own team or a change to a page. Open
an issue, or email the address below.

[CONTRIBUTING.md](CONTRIBUTING.md) explains how to add a page, the rules for the content, the checks each page must
pass, and how the figures, stylesheet and logo work. Everyone who takes part follows the
[Code of Conduct](CODE_OF_CONDUCT.md). Report a security problem privately, as [SECURITY.md](SECURITY.md) explains.

## Contact

Questions, corrections or ideas? Reach out at [miri@patitur.com](mailto:miri@patitur.com).

## License

MIT; see [LICENSE](LICENSE). The letters in the logo are drawn from Baloo 2, which is under the SIL Open Font License 1.1.
