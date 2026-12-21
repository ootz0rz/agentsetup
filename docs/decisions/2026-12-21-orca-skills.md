# 2026-12-21: Orca's skills go into `sbx`'s store, and the wizard offers all of them

## Context

An agent in a sandbox did not know Orca's Linear commands until the `orca-linear` skill was
installed. Orca's own install button failed there: "Needs attention · Orca can't write to
~/.claude/skills". The cause: `sbx` keeps skills in one store on the host and shows it
read-only to every sandbox. `sbx skills add`, run on the desktop, put the skill in, and a
running sandbox saw it at once.

H then listed the Orca skills he wanted and asked which to install.

## Decision

H, 2026-12-21: "given that skills only enable easier discovery and usage is always
possible anyways, let's add all the skills I and you listed. The wizard should give a full
explaination of what each does so the user can always pick/choose what they want."

1. **`machine` installs Orca's skills into `sbx`'s shared store**, with `sbx skills add`.
   The store belongs to the computer, not to a sandbox: every sandbox sees it, and it
   outlives any of them.
2. **Every skill is offered, each with a full explanation, and the user ticks.** Seven are
   listed: `orca-linear`, `orchestration`, `orca-cli`, `computer-use`, `orca-emulator`,
   `orca-emulator-android` and `orca-per-workspace-env`.
3. **All are ticked by default.** The first build also listed `linear-tickets`, the old
   name of `orca-linear`, unticked. H, later on 2026-12-21: "why bother with the old name?
   no need for that". It was taken out.
4. **A skill left out is remembered** and not offered again until the user asks.
5. **The wizard says that Orca's install button fails in a sandbox and that this is
   expected.**

## Why

- A skill is a set of instructions, not a permission. The `orca` program is in the sandbox
  with or without it, so leaving a skill out blocks nothing. Putting one in only saves the
  agent from finding the commands by trial.
- One store per computer means one step in `machine`, not one per project.

## Limits

- **The names are not confirmed against Orca's repo.** They come from third-party listings
  of it. `orca-linear` is confirmed: `sbx skills add` installed it. If `sbx` refuses a
  name, the wizard says so and names the command that adds every skill the repo has
  (roadmap C41).
- **How the wizard reads `sbx skills ls` is a guess** at its layout, backed by a look in
  the store's folder on Windows. Wrong in the harmless direction: it would offer a skill
  that is already there (roadmap C41).
- `computer-use` does nothing in a sandbox, which has no desktop. It is listed because H
  asked for all of them.

## `orca-per-workspace-env`, and what it is not

H, 2026-12-21: "seems like a good thing to add when we have multiple workspaces trying to
test wordpress all at once? Or is there a better option?"

The skill is the guide to an Orca feature in which every workspace boots its own runtime
from a recipe in the repo. It is experimental, and a workspace run that way is outside the
project's sandbox, so the token and network limits do not cover it. For several WordPress
sites at once the simpler route is one stack per worktree inside the one sandbox.

H: "this is a question particular to lotus-workspace, not for all agents in general, so
should not be part of the setup script for now." So the skill stays in the list like any
other, the wizard does nothing more about it, and the question is written up in
`lotus-workspace` as `docs/dev-environment-notes.md`.
