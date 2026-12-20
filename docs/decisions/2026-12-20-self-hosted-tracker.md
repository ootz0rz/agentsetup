# The task system will be self-hosted

_2026-12-20 · Decided by H. Which tracker is not yet decided._

_Updated 2026-12-20, later the same day: H relaxed this. Self-hosting is no longer required
and working with Orca's task list ranks above it. See
[2026-12-20-orca-native-tracker.md](2026-12-20-orca-native-tracker.md)._

## Context

The plan to keep tasks on GitHub issues ran into two problems the same day it was proposed
([tracking model](2026-12-20-tracking-model.md)):

- GitHub has one switch for writing to issues. A token that may comment may also edit, and
  may delete attached plans for good. H: "Hmm this isn't good. Are we using the wrong tool
  for the job then?"
- Agents act as H on GitHub, so nothing on an issue shows who wrote it. H: "Not as critical
  but would be nice to know where changes come from".

Two routes were set out: stay on GitHub and give agents read-only access to issues
(Route 1), or self-host a tracker that gives each agent its own account and a role without
delete (Route 2). Detail: [replacing-docs-with-tasks.md](../replacing-docs-with-tasks.md).

## Decision

**Decided by H:**

- "I want to go with Route 2." The task system is a tracker H hosts himself.
- It must be "pleasant for me to use, and can hit our requirements".
- Working well with Orca is wanted but not required: "ideally...but not a hard requirement
  I don't think?"

**Not decided:** which tracker. H's first impression: "Plane seems to be the most modern
solution." H also raised AgentRQ. The shortlist and what is known about each is in
[replacing-docs-with-tasks.md](../replacing-docs-with-tasks.md#candidates-after-h-chose-route-2).

## Why

- A self-hosted tracker can give every agent its own account, so changes are attributed.
- Roles can allow commenting and moving tasks without allowing deletion of H's records.
- The database sits on H's disk. A nightly dump to a place no sandbox reaches gives tasks
  the same "history to fall back on" that git has, whatever the roles allow.
- It does not depend on where code is hosted, which matters for the non-GitHub repos H
  expects later.
- H is willing to run it: "I don't mind self-hosting a tasks solution as well".

## Alternatives

- **Route 1: GitHub issues, agents read-only.** Costs nothing to run. Kept as the fallback
  if no tracker passes a trial.
- **A hosted tracker such as Linear.** The most polished, and one of the four sources Orca
  reads natively. Not self-hosted, so the data and its backups would not be H's.

## Learnings

- 2026-12-20: Orca's task list reads from GitHub, GitLab, Linear and Jira only. None of the
  modern self-hosted trackers is among them. A plugin route for other sources is an open,
  unreviewed pull request on Orca's repo. So for any tracker on the shortlist, "works with
  Orca" means agents reach it through MCP from inside their worktrees, and H uses the
  tracker's own web page.
- 2026-12-20: The newer "agent" trackers come in two kinds. Some are trackers agents connect
  to (Plane, It's a Plan). Others also launch the agents (Multica, AgentRQ, Paperclip),
  which is the job Orca already does here.
- 2026-12-20: Plane's free edition protects H's records better than first reported: an
  ordinary member can delete only what it created, and nobody can delete another person's
  comment. It leaves out custom fields, approval rules, pull request linking and the phone
  app.
