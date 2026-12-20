# Protecting a repo from a rogue agent

_Added to on 2026-12-20: tags are protected too. See
[2026-12-20-tag-protection.md](2026-12-20-tag-protection.md)._

_2026-12-20 · Decided in the setup conversation between H and Claude. Not applied to any repo yet._

## Context

Asked what merge protection he wanted, H set the bar: "main thing i want to protect against
is a rogue ai agent rewriting history and deleting everything in the repo, how can we
accomplish this? i dont mind if commits/prs land, as there is always history to fall back
on".

So the goal is narrow. It is not to stop bad commits. It is to make sure history survives.

## Decision

Three layers, each stopping a different thing.

1. **The agent's token cannot administer.** It is limited to one repo and has no
   Administration permission. It cannot delete the repo, change its rules, or reach any
   other repo.
2. **A ruleset on the default branch.** Deletion is restricted and force pushes are blocked.
   Nobody is on the bypass list, H included.
3. **A copy off GitHub.** A nightly `git pull --ff-only` into H's clone on the desktop.

Accepted: commits and pull requests may land on the default branch without review.

## Why

- Layer 1 is what makes layer 2 hold. A token that could administer the repo could remove
  the ruleset.
- Layer 2 is the direct answer. With deletion and force push blocked, every commit that ever
  reached `main` stays reachable.
- Layer 3 covers what GitHub's rules cannot, including a mistake in layers 1 and 2. A
  fast-forward-only pull never overwrites local history. If `main` were ever rewritten the
  pull would fail, and the failure is the alarm.
- An empty bypass list means the protection does not depend on which account is acting.
  This matters because the agent's token acts as H.
- Rulesets on private repos need GitHub Pro. H has it.

## Alternatives

- **Require review before anything reaches `main`.** Stronger, but H does not need it, and it
  would slow every change.
- **Trust the sandbox alone.** The sandbox protects the desktop. It does nothing for the
  repo on GitHub, which the agent reaches with a token.

## Learnings

- 2026-12-20, later: the token now covers all of a project's repos rather than one, and no
  longer has the Issues permission. Layer 1 is otherwise unchanged: no Administration, and
  nothing outside the project.

- 2026-12-20: Only the default branch is protected. An agent can delete or force-push other
  branches. Accepted so far, since H's concern is the history on `main`.
- 2026-12-20: The protection covers git and nothing else. Issues, comments and artifacts can
  be edited by the agent's token, and artifacts can be deleted for good. This matters if
  plans and decisions move onto issues. See
  [replacing-docs-with-tasks.md](../replacing-docs-with-tasks.md), gap 2.
- 2026-12-20: The nightly pull is designed and not built. Roadmap phase 11.
