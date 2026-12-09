# The short prompt

Paste this with two links. That is the whole handoff.

```
Repo:   <your repo url>
Link:   <channel or video url>

Read playbook/README.md and follow it in order.
Ask me the questions from `python -m pipeline.cli interview --link "<link>" --json` first,
in one message, and wait for my answers.
Tell me which parts you will do with AI and which I have to shoot, license or supply.
Before any download, ask me if the video is mine or I have permission; if yes use
`ingest --rights ...`, if no use the transcript and public metadata only.
Do not copy scripts, do not clone a voice or a face.
Skip anything I say I already have.
```

Three sentences of context beat a page of instructions: the playbook carries the rest, and
`AGENT-TASK.md` carries the output format.
