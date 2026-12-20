# 2026-12-20: Tags are protected as well as the default branch

## Context

The protection agreed earlier covers the default branch
([repo protection](2026-12-20-repo-protection.md)). While reading `lotus-workspace` to
draft its first-run brief, it turned out the live site is deployed from tags: H checks out
a `vX.Y.Z` tag on the server, and that is what is served. An agent's token (Contents,
read and write) can move or delete a tag. So the one ref that decides what is live was the
one ref not covered.

H was asked whether the wizard should also protect tags. H, 2026-12-20: "yes".

## Decision

The wizard adds a second ruleset to every repo of a project, named
`agentsetup: protect tags`:

- target: tags, all of them
- rules: no update, no deletion
- nobody exempt

Creating a tag stays allowed.

## Why

- **All tags, not only `v*`.** The wizard is the same for every project and does not know
  a project's tag scheme. A tag that may be moved is rare and can be excluded by hand.
- **Nobody exempt, H included.** An agent works under H's account. An exemption for H
  would be an exemption for the agent. The default-branch ruleset is built the same way.
  To move or delete a tag, H switches the ruleset off in the repo's settings, which an
  agent's token cannot do.
- **Creation is not restricted.** With nobody exempt, restricting creation would stop H
  from tagging a release at all.

## What it leaves open

- An agent can create a new tag. For `lotus-workspace` a new tag is not served unless H
  checks it out on the server.
- Branches other than the default are still unprotected.

## Alternatives

- **Restrict creation too, with H as the only exempt actor.** Not possible while agents use
  H's account. It becomes possible if agents get their own GitHub identity (roadmap H7).
- **Protect only `v*`.** Turned down as above.

## Learnings

- GitHub's ruleset API takes `target: "tag"` and has separate rule types for creation,
  update and deletion ([facts](../facts.md#github-protection-tokens-actions)).
- Its docs describe `~ALL` as "all branches". That it means all tags in a tag ruleset is
  expected, not confirmed. If GitHub refuses it, the step fails with GitHub's message and
  nothing else is affected (roadmap C37).
- Tested only against the stand-in `gh`.
