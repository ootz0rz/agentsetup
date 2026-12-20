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
