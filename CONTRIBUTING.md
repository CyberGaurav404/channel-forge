# Contributing to channel-forge

Thanks for looking. This project is small on purpose: two dependencies, a plain
`unittest` suite, and no build step. You can read the whole pipeline in an afternoon.

## Ground rules

These are not style preferences. A pull request that breaks one will be turned down:

1. **No video downloads.** Metadata and thumbnails only. `ingest` handles a single video you
   have the right to, and nothing else.
2. **No re-uploads, re-cuts, or identity cloning.** No cloned voices, faces, or names.
3. **No invented facts.** Beats carry the "flag it, don't fill it" rule. Never add a number,
   quote, or source the pipeline cannot point at.
4. **Two core dependencies stay two.** `PyYAML` and `Pillow`. Anything else is an optional
   extra in `pyproject.toml` and must degrade gracefully when missing.

`AGENTS.md` states these for coding agents. `playbook/restrictions.md` says what the tool
must refuse and what to offer instead.

## Setting up

```bash
git clone https://github.com/CyberGaurav404/channel-forge.git
cd channel-forge
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Python 3.12 is the target. The suite must pass with no API keys and no network.

## Making a change

1. Open an issue first for anything larger than a typo or a one-line fix. Say what you want
   to change and why.
2. Branch from `main`: `git switch -c fix/short-description`.
3. Keep the change narrow. One stage or one document per pull request.
4. Add or update a test in `tests/` for any behaviour change. Fixtures live in `fixtures/`
   and are committed — that is what keeps the CI demo run honest.
5. If you add a command, update all five places that describe commands: `README.md`, the
   `pipeline/cli.py` docstring and help text, `AGENTS.md`, `skills/channel-forge/SKILL.md`,
   and `skills/channel-forge/references/commands.md`. `tests/test_skill.py` checks that the
   skill's reference index matches the folder, so it will catch the last one for you.
6. Run the full check before you push:

```bash
python -m unittest discover -s tests -v
ruff check .
bash skills/channel-forge/scripts/check-env.sh
```

7. Open the pull request against `main` and fill in the template.

## Adding a pipeline stage

Every stage is the same shape, so copy the nearest one:

```
pipeline/<stage>.py   a pure function: inputs -> dataclasses / dicts, no printing
pipeline/cli.py       a subcommand that parses args and writes files
tests/test_<stage>.py one test per behaviour you claim, using fixtures
docs/<stage>.md       what it reads, what it writes, what it refuses to do
```

Stages must not call `sys.exit`, print progress, or read `os.environ` at import time. Write
files only under the `--out` path you were given.

## Style

- Ruff, line length 100.
- Type hints on public functions. `from __future__ import annotations` at the top.
- Dataclasses over dicts for anything a test asserts on.
- Docstrings say what the function refuses to do, not only what it does.
- British or American spelling is fine; be consistent inside one file.

## Documents

`README.md` is for someone deciding whether to use this. `AGENTS.md` is for an agent that
already has it. `docs/` explains one stage at a time. Keep the tables and the layout block
in `README.md` in sync with the actual tree — they drift faster than anything else.

## Commit messages

```
stage: what changed

Why it changed, in one or two sentences. Reference the issue number.
```

Prefix with the stage (`vision:`, `captions:`) or the area (`docs:`, `ci:`, `skill:`).

## License

By contributing you agree your work is released under the MIT license in `LICENSE`.
