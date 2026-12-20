# Decisions: the record of what we chose and why

An append-only history. It keeps a later reader, human or agent, from re-opening a settled
call or quietly contradicting one. This is the same job `docs/retros/` does in the lotus
repos.

## Format

One file per decision or closely related group, named `YYYY-MM-DD-slug.md`. Each has:

- **Context**: what prompted it
- **Decision**: what was chosen. Say plainly if a part is only proposed
- **Why**: the reasoning
- **Alternatives**: what was considered and turned down
- **Learnings**: what we found out, added over time

Rules:

- A record is not rewritten when the decision changes. A new record is added and the old one
  gets a line at the top pointing to it.
- A record may be updated when a proposed part becomes decided, or when a learning is added.
  Date the addition.
- H's words are quoted where they set a requirement.

## Entries

Newest first.

- [2026-12-20-second-agent-review.md](2026-12-20-second-agent-review.md): **before a pull
  request is marked ready, an agent that did not write it reviews it**, and the pull
  request records what it found (H). A dispatcher, so agents pick work up themselves, is a
  to-do for later
- [2026-12-20-lotus-first-run.md](2026-12-20-lotus-first-run.md): **the lotus-workspace
  overhaul is the agent's first task and starts from `docs/first-run.md` in that repo**:
  look and try, agree a plan with H, then carry it out (H). `ootz0rz/lotus` is retired
- [2026-12-20-tag-protection.md](2026-12-20-tag-protection.md): **a second ruleset stops
  tags being moved or deleted**, nobody exempt; creating a tag stays allowed (H)
- [2026-12-20-merge-and-sub-issues.md](2026-12-20-merge-and-sub-issues.md): **an agent
  merges its own pull request once H approves, and not before; one issue is for one repo**,
  with a sub-issue per repo for a feature that spans repos (H). Approval is given in the
  agent's session; nothing on GitHub enforces it
- [2026-12-20-wizard-revision.md](2026-12-20-wizard-revision.md): **the wizard is rewritten
  for Linear and Orca**: a project is one sandbox and one or more repos; the working
  agreement goes into each repo's `AGENTS.md` and `CLAUDE.md` only points to it (H); the
  first version is kept as commit `70c3771`. Tested offline only
- [2026-12-20-orca-native-tracker.md](2026-12-20-orca-native-tracker.md): **the tracker
  must be one Orca's task list can read; self-hosting is no longer required. The tracker is
  Linear**, Free plan to start, one team for all projects to begin with (H)
- [2026-12-20-self-hosted-tracker.md](2026-12-20-self-hosted-tracker.md): the task system
  will be a tracker H hosts himself (H). Relaxed the same day by the record above
- [2026-12-20-tracking-model.md](2026-12-20-tracking-model.md): **copying status onto a
  board is rejected** (H). Tasks are read from their repos, never copied; an agent deals
  only with its own repo. Replacement proposed, not yet agreed: status, fields and type live
  on the issue itself
- [2026-12-20-repo-protection.md](2026-12-20-repo-protection.md): three layers so a rogue
  agent cannot rewrite or delete history: a one-repo token without admin rights, a ruleset
  on the default branch, a nightly fast-forward-only pull. Unreviewed commits landing is
  accepted
- [2026-12-20-foundations.md](2026-12-20-foundations.md): the starting shape: one sandbox
  per project with no host folders, Claude only, private repos on the personal account,
  Tailscale for access, a uv-run Python wizard, tokens never seen by an agent
