---
name: commit-cmd
description: Print one ready-to-paste git commit command for the changes in the working tree, without running it. Use when the user types commit-cmd or /commit-cmd, or asks for a commit command to run themselves.
argument-hint: "[subject or intent]"
---

# commit-cmd: give me a commit command to run myself

**Output a single runnable `git` command with its message. DO NOT run it.**

The user runs the command. Your job is only to produce it.

## Hard rules

- **DO NOT execute** the commit. No `git commit`, no `git add` and no `git push` via tools. Print the command as a
  block the user can paste.
- **Always start with `git add .`** to stage the whole working tree. Do **NOT** stage files one by one, and do **NOT**
  propose a commit of only some paths.
- If `.gastown-ignore` is untracked, follow with `git reset -q .gastown-ignore`. It is a tool's empty marker and stays
  out of git.
- One command only. No `--amend`, no `--no-verify`, no `git push`.

## What to do

1. Look at what changed, reading only: `git status -s` and `git --no-pager diff --stat HEAD`. Name any untracked file
   that the user may not expect in the commit.
2. If something in `src/` changed and `docs/` did not, say so in one line: the commit hook will stop until `make build`
   has run.
3. Write a **Conventional Commits** message:
   - Subject: `type(scope): summary`, with feat, fix, refactor, docs, chore or test.
   - Body (`-m`): what changed and why, and any temporary workaround with when it will be fixed.
   - Trailer (`-m`): the `Co-Authored-By` line your session gives you for commits.
   - If the user gave a subject or an intent, use it: $ARGUMENTS
   - Use no backtick, `$` or `!` inside the double quotes, because the shell would act on them.
4. Print exactly one fenced `bash` block with the full command. Then stop.

## Output shape

```bash
git add . && git reset -q .gastown-ignore && git commit -m "type(scope): summary" -m "What changed and why." -m "Co-Authored-By: ..."
```

## Source

- From: miri-py, `.claude/commands/commit-cmd.md`, at commit `fb7c22d`
- Changed here: made into a skill; leaves out `.gastown-ignore`; mentions the `docs/` build; takes the trailer from the
  session instead of naming a model
