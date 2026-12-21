# CLAUDE.md

Guidance for any agent, and any person, working in this repository.

## What this is

`agentsetup` is the control repo for H's self-hosted AI engineering team: one always-on
Windows desktop that runs coding agents inside Docker sandboxes, one sandbox per project
holding that project's private GitHub repos, tasks in Linear, agents started from Orca, and
H directing the work from a laptop or a phone.

It holds three things:

- the setup wizard, `agentsetup.py`
- the files the wizard adds to each project repo, in `templates/`
- the record of how the platform is designed and why, in `docs/`

**H** is the owner: architect and lead. H approves designs, commits, and merges.
Full picture: [docs/project.md](docs/project.md).

## How far the wizard has been tried

- The version of 2026-12-20 ran for real once, on H's desktop: `machine` and `project` for
  `lotus-workspace`. Its automatic steps worked. Several by-hand steps described screens
  that do not exist. Everything that run showed is in
  [docs/wizard-updates.md](docs/wizard-updates.md).
- The version of 2026-12-21 fixes those and adds steps. It has been tested against stand-in
  `gh` and `sbx` programs on Linux only. Do not call any of its new steps working until H
  has run them (roadmap C40).
- Running it for real is H's to start, on the desktop. Do not run it for real without H's
  go.

## Docs are canon: read these first

This file is only the index. Read in order:

1. [docs/project.md](docs/project.md): what we are building, for whom, and the hard requirements
2. [docs/roadmap.md](docs/roadmap.md): status, every open to-do, and what is waiting on H
3. [docs/architecture.md](docs/architecture.md): the design, split into settled, proposed and open
4. [docs/facts.md](docs/facts.md): what the tools actually do, each with its source and the date checked
5. [docs/decisions/](docs/decisions/README.md): dated decision records. The *why*. Settled calls are not re-opened without a new reason
6. [docs/replacing-docs-with-tasks.md](docs/replacing-docs-with-tasks.md): analysis of moving a
   project's `docs/` system onto tasks, and what would be missing. Written for GitHub
   issues; not yet redone for Linear
7. [README.md](README.md): the wizard as built: its commands, what each changes, the token,
   the Linear key, the skills, the setup check
8. [docs/wizard-updates.md](docs/wizard-updates.md): the first real run, what it showed, and
   the state of every change it called for. Holds the Orca labels as seen on H's screen

Status lives only in the roadmap. Do not restate it elsewhere; it drifts.

## How to work here

- **Discuss, agree, then change.** Reading and research need no permission. Writing files,
  running the wizard, and touching GitHub or a sandbox wait for H's go. H, 2026-12-20: "We
  should work together at each step to make sure that the architecture makes sense, and that
  we're using the tools I actually want to use."
- **Leave commits to H.** Agents write files here. H reviews, commits and pushes. An agent
  commits only when H asks for that commit, and never pushes.
- **Secrets never pass through an agent.** No token is pasted into a chat, read by the
  wizard, or written to a file in this repo. Tokens go straight from H's clipboard into the
  prompt of `sbx` or `gh`.
- **Keep this repo out of an agent token's reach unless H says otherwise.** It decides
  what agents may do. One exception stands: the token for `lotus-workspace` covers it, "on
  purpose for now" (H, 2026-12-21). So an agent in that sandbox can read this repo and
  push to it, and this repo has no rulesets.
- **No key either.** A Linear key goes from H's clipboard into Orca, the same way.
- **Check what the tool does today before designing around a limit.** The first tracking
  design worked around a GitHub limit that GitHub had removed a month earlier. Read the
  vendor's changelog first, and record what you find in `docs/facts.md`.
- **A label comes from a screen, or it is not written.** When telling H where to click, or
  writing a by-hand step, name a menu, button or setting only if it was read off H's
  screen or off the vendor's page for the version in use. Say which version. Never from
  memory, an older page or release notes. On the first real run four labels were wrong
  that way. If it has not been seen, say "not seen" and ask for a screenshot.
- **A workaround is not a fix.** When a step fails, find what is missing. H, on being
  offered a way round an agent that could not read its task: "That's not a proper …
  test. … What are we missing here??"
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
