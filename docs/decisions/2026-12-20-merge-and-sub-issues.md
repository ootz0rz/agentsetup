# 2026-12-20: Agents merge after approval; one issue is for one repo

## Context

The revised wizard's working agreement carried two lines H had not agreed
([wizard revision](2026-12-20-wizard-revision.md)): "H merges. Do not merge your own pull
request", and a rule that a task spanning repos uses one pull request per repo under the
same issue id. H was asked to keep, change or drop each.

## Decision

H, 2026-12-20:

- "For agent's once approved we'll allow them to merge. I want to be overseeing, but not
  dealing with all the minutae."
- "One PR per repo makes sense to me too. But maybe a different issue in Linear, sub issues
  per repo?"

So:

1. **An agent merges its own pull request once H has approved it, and not before.**
2. **One issue is for one repo.** It has one branch and one pull request. A feature that
   touches several repos is a parent issue with one sub-issue per repo. This is the shape
   proposed earlier in [architecture §5](../architecture.md#5-tracking-work-linear); the
   template had drifted from it.
3. An agent that finds its issue needs a change in another repo does not make it. It asks
   if it is blocked, and otherwise lists the change as follow-up work.

## Why

- H wants to decide, not to operate. Approval is the decision; pressing merge is the chore.
- One pull request per issue keeps Linear's rules unambiguous: a draft opens, the issue is
  In Progress; it merges, the issue is Done. What Linear does when two pull requests in two
  repos name one issue was never tested, and now does not need to be.
- A sub-issue per repo also matches how Orca works: one worktree is in one repo.

## How approval is given, and what does not enforce it

- **H approves by saying so in the agent's session**, from Orca on the Mac or the phone.
- GitHub's Approve button cannot be used. The agent opens pull requests under H's account,
  and GitHub does not let an account approve its own pull request
  ([facts](../facts.md#linear)).
- For the same reason, a ruleset that requires an approval before merging cannot be
  switched on: nobody could give the approval. So nothing on GitHub stops an agent merging
  early. The working agreement is the only thing that does.
- This is within what H accepted when the protection was designed: "i dont mind if
  commits/prs land, as there is always history to fall back on". The default branch still
  cannot be deleted or force-pushed.
- For `lotus-workspace` a merge to `main` does not reach the live site, which is deployed
  from tags ([facts](../facts.md#the-lotus-workspace-repo)).

## Added with this change, for H to keep or drop

- "Approval covers the pull request as it stood when H gave it. If you push anything
  afterwards, say what changed and ask again." Without it, one approval would cover
  whatever the agent pushed next.
- "Nothing else counts as approval: not silence, not passing checks, not an earlier
  approval of a different pull request."

## Alternatives

- **Approval as a comment or label on the pull request.** An idle agent does not watch
  GitHub, so H would still have to go to the session to tell it. Turned down as an extra
  step.
- **Give agents their own GitHub identity** (a second account or a GitHub App), so H can
  approve on GitHub and a ruleset can require it. This is what would make the rule
  enforceable. Not decided; it is roadmap H7.
- **Keep one issue across repos.** Turned down by H in favour of sub-issues.

## Learnings

- Linear can mark a parent Done when all its sub-issues are, and the reverse. Both are off
  on H's team. Git-driven status changes set them off too
  ([facts](../facts.md#linear)).
- Not tested: whether Orca's task list shows sub-issues (roadmap C35), and whether the
  agent's token can perform the merge (C36).
- Tags are outside the current protection, and `lotus-workspace` goes live from a tag.
  Raised with H as roadmap H27.
