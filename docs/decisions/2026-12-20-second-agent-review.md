# 2026-12-20: A second agent reviews before H does; the dispatcher waits

## Context

H described the workflow he wants to end up with
([project.md](../project.md#the-workflow-h-wants-to-end-up-with)). Set against what was
built, three things were missing: agents creating tasks, agents picking tasks up by
themselves, and agents reviewing each other's work
([architecture §8](../architecture.md#8-toward-agents-that-pick-up-work-themselves-open)).
Review was the one that needed no new access. H was asked whether to add it now.

## Decision

H, 2026-12-20: "I want the second agent review. Dispatcher well add as a to-do item for
later. Commit agent setup once done."

1. **Review by a second agent is part of the working agreement.** Before a pull request is
   marked ready, an agent that did not write the change reviews it. The reviewer starts
   fresh: it is given the issue and the changes, not the author's account of them. It
   checks the changes against the issue and the repo's rules and runs the verification
   again. The author fixes or answers each finding, and writes the outcome into the pull
   request. This happens every time the pull request is marked ready.
2. **"Ready" means the agents have finished.** It is the signal that it is H's turn.
3. **The dispatcher is a to-do for later** (roadmap phase 12). Until then H starts each
   task from Orca.
4. **The `agentsetup` revision was committed** by Claude on that instruction, as the
   commit after `70c3771`. Not pushed.

## Why

- H wants to oversee, not to be the first reader of every change.
- A reviewer that starts without the author's reasoning cannot be talked into the author's
  mistakes. That is the point of "do not give it your own account of why they are right".
- The rule needs nothing new: no key, no second account, no extra tool.

## Limits, said plainly

- **It is not an approval.** Every agent is H on GitHub, so a review is a note in the pull
  request. GitHub records nothing.
- **Nothing enforces it.** The pull request template has a section and a checkbox for it.
  An agent that skips the review has an empty section, which H can see.
- **Author and reviewer are the same model** until a second kind of agent is added. Codex
  as a second agent is on the later list; a different model reviewing is the stronger form.
- **It costs a second pass** on every pull request, small ones included.
- **Not seen working.** Whether an agent in a sandbox can start a fresh subagent or
  session there is roadmap C39.

## Alternatives

- **A separate reviewer session that H starts for each pull request.** More independent,
  but it puts H back in the loop for every change.
- **Review only above some size.** Turned down as a judgment call the author would be
  making about its own work.
- **Build the dispatcher first.** H put it later. The sandbox, token, rulesets and working
  agreement are needed either way, so nothing built now is wasted by it.

## Learnings

- Orca may already have the dispatcher: bots that a label on a Linear issue can start.
  Read only second-hand so far ([facts](../facts.md#orca), roadmap C38).
