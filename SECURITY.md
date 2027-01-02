# Security Policy

## Reporting a vulnerability

Report it privately. Do not open a public issue or pull request.

- **Email:** [miri@patitur.com](mailto:miri@patitur.com), with "EDLC security" in the subject.
- **On GitHub:** if the repository's [Security tab](https://github.com/miri-whl/edlc/security) shows a
  "Report a vulnerability" button, you can use that instead. Only the maintainers see the report.

Say which page, script or commit it is in, how to reproduce it, and what an attacker gains.

We aim to answer within 3 business days. If we decide not to act on a report, we tell you why.

## What counts

This repository holds a static site, the scripts that build it and a few examples. There is no server code, no
login and no form. These count as security problems:

- A way to run someone else's script on a page of the site.
- A request to Google Analytics, or an analytics cookie, before the reader chooses "Allow" or after they choose
  "No thanks".
- A private detail published by mistake: a password or key, a person's details, or a private address or path.
- A GitHub Actions workflow that a pull request could use to change the repository or the site.
- A build script that writes outside this repository.

The clone detectors that `examples/clone-bench` runs are other people's programs. It downloads some of them, and they
run with your own permissions. Report a problem in one of them to its own project.

A wrong fact, a broken link or a layout problem is not a security problem. Open an
[issue](https://github.com/miri-whl/edlc/issues) for those.

## Supported versions

Only the current `main` branch, which is what the live site shows.
