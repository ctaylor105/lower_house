# CLAUDE.md

Guidance for Claude Code (and anyone else) working in this repo.

## What this is

lowerhouse is the owner's general repo of shared Python tools: plugin containers and import-time plugin discovery,
file helpers, collections, mixins and small maths helpers. Other projects install it from the owner's local devpi
index (`http://localhost:3141/chris/dev/+simple/`): structures uses the plugin system, file helpers and `sigfig`;
moveright uses the ellipse helpers. There is no app, server or database.

**Status: in development (version 0.x).**

The owner is a single developer who reviews every change. **Other Claude sessions may be working in this repo at the
same time** (often from the projects that use it), so the working folder may be on someone else's branch.

## Read first

- `README.md`: setup, tests, release steps, package overview.
- `docs/architecture.md`: modules, the plugin system, rules, tests, known limitations.
- `docs/workflows.md`: the plugin workflows traced to `file:line` (generated, see below).
- `docs/roadmap.md`: planned changes and what has been decided about them.

## Commands

```bash
venv/bin/python -m pytest -q                   # all tests; always venv/bin/python, not a system python
venv/bin/python scripts/gen_workflow_docs.py   # after code changes: regenerates docs/workflows.md/.json
venv/bin/python -m build                       # release builds (dist/), see README
```

## Rules

**Git**
- `master` is the main branch. Always start new work on a new branch from `master`, and don't switch the branch of
  a working folder another session may be using: work in a separate `git worktree` when unsure.
- Before merging back, merge `master` into the branch (it may have moved on), run the tests, then merge the branch
  into `master` (fast-forward where possible), run the tests again and delete the branch. Only merge when the owner
  has reviewed the branch and says to. Ask the owner to push. Never push.
- The terminal has no GitHub login: the owner pushes from their IDE (with "Push tags" ticked for releases).
- Never commit `venv/`, `dist/`, `__pycache__/`, `.idea/` or anything under `ref/`, `examples/` (git-ignored).

**Releases and versions**
- A release is an upload of a new version to devpi, done only when the owner confirms. Changes merged in between
  don't bump anything: each adds a plain-English line under `## Unreleased` at the top of `CHANGELOG.md`, written for
  the projects that use lowerhouse.
- Version numbers are MAJOR.MINOR.PATCH: MINOR for new capability or a change in behaviour other projects can
  notice, PATCH for fixes and docs, MAJOR for a change that breaks calling code. The version stays 0.x until the
  owner calls the API stable.
- The version is written once, as `__version__` in `src/lowerhouse/__init__.py`; `pyproject.toml` reads it.
- The release commit bumps `__version__` and the README's "**Version x.y.z**" line, renames `## Unreleased` to
  `## x.y.z (date)` and starts a new empty Unreleased section; `tests/test_release.py` fails if they disagree. Tag
  it `v<version>` (annotated), build, and upload to devpi (README). The owner logs in to devpi; never handle the
  password.
- Projects that use lowerhouse upgrade on their own branch after a release; don't work around a missing lowerhouse
  feature in those projects.

**Code**
- Python 3.10+ (`requires-python`; the venv and the projects using it are 3.14), lines up to 120 characters, type
  hints, short docstrings that say why.
- Keep it general: nothing here may import from or know about the projects that use it.
- Behaviour other projects rely on (plugin lookup order, `PluginFinder` imports) needs a test before it changes.

**Docs**
- When a workflow changes, update `scripts/workflow_map.py` and regenerate the docs; `tests/test_workflow_map.py`
  fails if they are stale.
- Keep `docs/architecture.md` (modules, rules, tests table) and the README current in the same change as the code.
- Decisions about future changes go in `docs/roadmap.md`, not only in conversation.

**Working with the owner**
- Plan larger changes first and wait for approval. On multi-phase work, stop at the end of each phase with a
  summary, how to try it, and open questions.
- Explain in plain English, and give the advantages and disadvantages of each option when asking for a decision.
