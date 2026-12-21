# The tracker must work with Orca's task list; self-hosting is optional

_The starting point "no Linear key for agents", agreed the same day, was reversed by [2026-12-21-agents-read-linear.md](2026-12-21-agents-read-linear.md)._

_2026-12-20 · Requirement set by H. Tracker chosen the same day: Linear._

## Context

Earlier the same day H chose a self-hosted tracker
([record](2026-12-20-self-hosted-tracker.md)). Looking at candidates showed that Orca's task
list reads from four sources only: GitHub, GitLab, Linear and Jira. None of the modern
self-hosted trackers is among them, so choosing one would mean no task list in Orca and no
"create a worktree from this task".

## Decision

**Decided by H:**

- Working with Orca's task manager now ranks above self-hosting: "Ok we don't HAVE to
  self-host, but it sounds like getting things working with Orca's task manager is higher
  priority."
- Paying for H's own seat is acceptable: "I don't mind spending the $6-10 for a seat for
  Plane or Linear or similar for myself".
- Open question from H: whether every agent would need a paid seat too.

**Decided by H, added 2026-12-20 after the seat question was answered:**

- The tracker is Linear. "Let's go with Linear. I'll pay for a Basic account to get us
  started."
- One team for all projects for now, not a team per project: "I don't think I'll create a
  team per project given the limits, for now, but I want to keep that as an option."

- A project is not a repo: "at minimum a project will have one repo. But there might be
  cases where a project will have multiple repos as well. Ex: a larger project that has a
  repo for backend and another for frontend, where we might differentiate between tasks for
  each repo but a single feature could span across both".

- Orca for attention, Linear for the record: "I like having ORCA tell me when an agent
  needs me, and then Linear is just the source of truth for work we're doing, finished,
  etc.." With that, six stages moved by H and by Linear's pull request rules, and no Linear
  key for agents to start with.

- All task management is in Linear, so the agent's GitHub token loses the Issues
  permission: "yes we can switch to doing all task management in Linear for now".

- The plan: Free to start, Basic when needed. H first said he would pay for Basic, then:
  "I'm using free Linear plan from now until we need to upgrade".

H created the team and the first project the same day. How Linear is set up is in
[architecture §5](../architecture.md#5-tracking-work-linear).

## Why

- H already uses Orca and wants to keep it. Orca's task list, its worktree-from-task flow
  and its phone app all depend on the tracker being one Orca reads.
- Of Orca's four sources, Linear is the modern one, it does not bill agents, and its keys
  can be limited both by permission and by team.

## Alternatives

- **Plane, It's a Plan and the other self-hosted trackers.** Orca cannot read them today. A
  plugin route is an open, unreviewed pull request on Orca's repo. Back in play if that
  ships.
- **GitHub issues with agents read-only** (Route 1). Orca-native and free. Seven fixed
  statuses, and agents could not write to tasks at all.
- **GitLab, self-hosted.** Orca-native and self-hosted, with delete kept to two roles. The
  least pleasant to use, and a large service to run.
- **Jira.** Orca-native, with five free service accounts for agents. Not what H is after.

## Learnings

- 2026-12-20: On Linear, agents do not need seats. An agent installed as an app is not a
  billable user, and an agent that works through H's own API key is H.
- 2026-12-20: Linear has the setting GitHub lacks. A key can be allowed to read, create
  issues and create comments without being allowed to change or delete existing issues.
  Keys can also be limited to chosen teams.
- 2026-12-20: Going hosted gives up one reason for Route 2: the database is no longer on
  H's disk. What remains is Linear's 30-day window for restoring deleted issues, and
  whatever export or backup is added.
- 2026-12-20: One team means the fence between projects is gone for now. Linear limits a
  key by team, so an agent's key would reach every project's tasks in the team. With a key
  that can only read, create issues and create comments, the exposure is reading and filing,
  not changing or deleting. Basic allows 5 teams if a project needs fencing later.
- 2026-12-20: With tasks in Linear, the agent's GitHub token has no need for the Issues
  permission. That removes the exposure that started this whole thread.
- 2026-12-20: Linear's GitHub integration can also sync GitHub issues both ways. That would
  be a second copy of each task, the thing H rejected in the first design. Leave it off.
- 2026-12-20: Orca's commands for agents can set status and fields and can delete comments,
  using whatever key the host's connection holds. They list no way to delete an issue. So
  the key on the agent's side matters more than the commands.
- 2026-12-20: H asked how he would know a task needs him with only six stages. Claude had
  said an agent's comment would reach his Linear inbox. That was wrong: Linear does not
  notify a person about their own activity, and an agent on H's key is H. The live signal is
  Orca's "Needs You"; the review signal is Linear's In Review. Identity turns out to matter
  for notifications, not only for knowing who did what.
- 2026-12-20: Through Orca's own Linear connection, an agent's changes would show as H,
  because the connection uses H's key. A separate identity would mean installing the agent
  as an app, and whether Orca can work that way is not known.
