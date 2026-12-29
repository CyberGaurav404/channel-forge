## What this changes

<!-- One or two sentences. If it fixes an issue, write "Closes #12". -->

## Which part

- [ ] a pipeline stage (name it: ______)
- [ ] the skill folder (`skills/channel-forge/`)
- [ ] the playbook or docs
- [ ] tests or fixtures
- [ ] CI, packaging or tooling

## Checks

- [ ] `python -m unittest discover -s tests -v` passes locally
- [ ] `ruff check .` is clean
- [ ] The demo run works: `python -m pipeline.cli kit --channel fixtures/sample-channel.json --transcript fixtures/sample-episode.srt --topic "test" --out /tmp/kit`
- [ ] Any new command is documented in `README.md`, `AGENTS.md` and the skill's `references/commands.md`
- [ ] No API key, token or personal path is included in the diff

## Guardrails

- [ ] This change does not add video downloading, re-uploading, or identity cloning
- [ ] Nothing in this change invents a fact, a number or a source

## Notes for the reviewer

<!-- Anything you are unsure about, or a decision you made and would like checked. -->
