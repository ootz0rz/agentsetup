# CLAUDE.md

Guidance for any agent, and any person, working in this repository.

## What this is

`agentsetup` is the control repo for H's self-hosted AI engineering team: one always-on
Windows desktop that runs coding agents inside Docker sandboxes, one private GitHub repo per
project, and H directing the work from a laptop or a phone.

It holds three things:

- the setup wizard, `agentsetup.py`
- the files the wizard adds to each project repo, in `templates/`
- the record of how the platform is designed and why, in `docs/`

**H** is the owner: architect and lead. H approves designs, commits, and merges.
Full picture: [docs/project.md](docs/project.md).

## Warning: the wizard is behind the design

`agentsetup.py`, `templates/board-sync.yml` and `README.md` implement a tracking design that
H rejected on 2026-12-20: status labels copied onto a project board by a workflow, using a
token that reaches every repo on the account. See
[docs/decisions/2026-12-20-tracking-model.md](docs/decisions/2026-12-20-tracking-model.md).

- Do not run `agentsetup.py board` or `agentsetup.py project` as they stand.
- The wizard has never been run against H's GitHub account or sandboxes. It was tested only
  against stand-in `gh` and `sbx` programs.

Remove this section when the wizard has been revised (roadmap phase 6).

## Docs are canon: read these first

This file is only the index. Read in order:

1. [docs/project.md](docs/project.md): what we are building, for whom, and the hard requirements
2. [docs/roadmap.md](docs/roadmap.md): status, every open to-do, and what is waiting on H
3. [docs/architecture.md](docs/architecture.md): the design, split into settled, proposed and open
4. [docs/facts.md](docs/facts.md): what the tools actually do, each with its source and the date checked
5. [docs/decisions/](docs/decisions/README.md): dated decision records. The *why*. Settled calls are not re-opened without a new reason
6. [docs/replacing-docs-with-tasks.md](docs/replacing-docs-with-tasks.md): analysis of moving a
   project's `docs/` system onto GitHub issues, and what would be missing
7. [README.md](README.md): the wizard as built. Out of date; see the warning above

Status lives only in the roadmap. Do not restate it elsewhere; it drifts.

## How to work here

- **Discuss, agree, then change.** Reading and research need no permission. Writing files,
  running the wizard, and touching GitHub or a sandbox wait for H's go. H, 2026-12-20: "We
  should work together at each step to make sure that the architecture makes sense, and that
  we're using the tools I actually want to use."
- **Leave commits to H.** Agents write files here. H reviews, commits and pushes.
- **Secrets never pass through an agent.** No token is pasted into a chat, read by the
  wizard, or written to a file in this repo. Tokens go straight from H's clipboard into the
  prompt of `sbx` or `gh`.
- **Keep this repo out of every agent token's reach.** It decides what agents may do.
- **Check what the tool does today before designing around a limit.** The first tracking
  design worked around a GitHub limit that GitHub had removed a month earlier. Read the
  vendor's changelog first, and record what you find in `docs/facts.md`.
- **Say what is checked and what is not.** Mark claims as *seen on H's account*, *read in the
  vendor's docs* (with the date), or *not tested*. Never write "verified" for something only
  read about.
- **Python runs under uv.** No bare `pip install`, no global packages.

## Write it down

| When this happens | Write it here |
|---|---|
| A decision is made, or an earlier one is reversed | a dated record in `docs/decisions/` |
| A to-do appears, changes or finishes | `docs/roadmap.md` |
| The design changes | `docs/architecture.md` |
| We learn what a tool does or does not do | `docs/facts.md`, with source and date |

A decision that is not written into `docs/decisions/` did not happen.

## Conventions

- File names are kebab-case. Decision records are `YYYY-MM-DD-slug.md`, newest first in the index.
- Dates are ISO (`2026-12-20`). Times are America/Toronto.
- On the desktop, repos live under `%USERPROFILE%\Workspace\_sbx\<repo>`.
- Line endings are LF everywhere (`.gitattributes`).
