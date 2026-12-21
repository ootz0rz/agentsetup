# 2026-12-21: An agent that starts another agent starts it in an Orca terminal, and closes it

## Context

The working agreement has an agent get its work reviewed by a second agent, and said only
"a subagent or a separate session". Orca can start an agent in more than one form: in a
terminal, or, when its Chat UI setting is on and the agent and host support it, as a
structured chat. H asked for one form.

## Decision

H, 2026-12-21: "As part of instructions for projects/workspaces, when they spawn agents, I
want them to spawn as terminal agents. This way once the agents are no longer in use by
the main orchestrator in orca, the orchestrating agent can close those agent terminal
windows as well. orca terminal close --tab"

In the working agreement, section "Agents you start":

1. An agent that starts another agent starts it through Orca as a **terminal agent**: in
   an Orca terminal of its own, in the same worktree, with a title that says what it is
   for.
2. It keeps the terminal's handle, and **closes the terminal and its tab when the agent is
   no longer needed**: `orca terminal close --terminal <handle> --tab`.
3. It closes only terminals it started, and none is left open when it marks the pull
   request ready or stops.
4. The reviewer in "Review by a second agent" is started this way.
5. The pull request template has a box for it: "Every agent terminal I started is closed".

Added by Claude, for H to drop if unwanted: if an agent cannot start another through Orca
at all, it has a subagent do the review and says so in the pull request. Starting agents
through Orca from inside a sandbox has not been seen working, and without this line a
failure there would stop every task at the review.

## Why

- H can see every agent that is running, in Orca, on any device.
- What the orchestrating agent started, it can clean up. Nothing piles up in the sidebar.
- It fits what Orca documents: a worker attached to a terminal that the coordinator
  created is left open by Orca's own release, and is closed with `orca terminal close`.

## What is known about the commands

- From Orca's CLI reference and orchestration pages, read 2026-12-21: `orca terminal
  create` takes `--worktree`, `--title` and `--command`; `orca terminal close --terminal
  <handle>` closes one terminal; `orca terminal send`, `read` and `wait` exist as used;
  `orca orchestration worker-start --terminal` reuses an existing pane and forces terminal
  behaviour.
- **`--tab` is from H.** Orca's reference page does not mention it. A third-party listing
  of Orca 1.4.154's commands shows `close [--tab]`.
- None of it has been run in the sandbox by us. The agreement tells the agent that the
  `orca-cli` and `orchestration` skills are the reference, and to say so if a command in
  the agreement is refused (roadmap C46).

## Alternatives

- **Claude Code's own subagents.** Nothing to close, but H cannot see them in Orca. Kept
  only as the fallback.
- **Orca's supervised workers with their own release** (`worker-release`), without a
  terminal the coordinator made. With Chat UI on these may start as chats. Not chosen: H
  asked for terminals.
