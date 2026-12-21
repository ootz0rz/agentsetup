# 2026-12-21: Agents read and update their own Linear issue

_Changes the starting point agreed on 2026-12-20, "no Linear key for agents"
([architecture §5](../architecture.md#stages-and-what-an-agent-may-do-in-linear))._

## Context

On the first real run an agent was started from a Linear issue in Orca. Orca gave it two
lines: "Linked Linear issue: AI-2" and the link. Not the description. The agent had no way
to read its task and said so. H was offered a workaround, pasting the task into the
session, and turned it down: "That's not a proper fucking test. I want the agent to be
able to read the issue and control it, by itself. What are we missing here??"

Three things were missing, and all three were added by hand that night:

1. A Linear connection on the Orca **inside the sandbox**. Orca keeps one Linear connection
   per host, and the one on the desktop does not reach the sandbox.
2. `api.linear.app` allowed from the sandbox. Until then Orca's connection got a 403.
3. The `orca-linear` skill, so the agent knows the commands
   ([record](2026-12-21-orca-skills.md)).

After that an agent read its task by itself.

## Decision

1. **An agent has Linear access, through Orca.** It reads its issue with
   `orca linear issue --current --full` before doing anything else.
2. **The key** is a personal API key from H's account, one per project, named
   `agent-<project>`, with Read and Write and nothing else, limited to the project's team.
   H, 2026-12-21: "AI Team, read/write only". H pastes it into Orca for the sandbox's host.
   The wizard never sees it.
3. **What an agent may do** (H, 2026-12-21: "Agreed with what you said"): read its issue
   and comments; comment on it; create follow-up issues; set its issue's status where no
   pull request event will. **Not**: delete or archive anything; change another issue that
   it did not create; rewrite a description H wrote.
4. **Status still moves by pull request** in the normal flow: draft, ready, merged. The
   agent leaves it alone.
5. **Follow-up work becomes issues**, created by the agent and listed in the pull request.
   This is the first piece of "it or I then create a set of tasks" in H's target workflow.
6. **The wizard** allows `api.linear.app` for every sandbox, and has a by-hand step for the
   key that comes up again when a sandbox is rebuilt.

## Why

- Orca passes only the id and the link. Without access the agent cannot start, or H copies
  every task into a session by hand, which is the minutiae H wants out of.
- The comparison in architecture §5 already had this row: with Write, "the agent as well"
  moves status, and the cost is that it can edit and delete.

## What it costs, said plainly

- **In Linear the agent is H.** Nothing there tells its changes from his. A separate
  identity would need the agent installed as a Linear app (roadmap C25).
- **The limits in point 3 are an agreement, not a permission.** Linear's key permissions do
  not separate "comment and create" from "edit and delete" once Write is given. Linear
  keeps a deleted issue for 30 days.
- **One team means every project in it.** Linear limits a key by team. With one team for
  all projects, a project's agent can reach every project's issues.
- **The key is inside the sandbox.** It has to be treated as something an agent there can
  use, and may be able to read. Where Orca keeps it has not been looked at.
- **A rebuilt sandbox has lost it.** The step is done again, with a new key.

## Alternatives

- **Paste the task into the session.** Turned down by H.
- **A key with only Create issues and Create comments.** Would stop edits and deletions.
  Not chosen: H wants the agent to control its issue, and whether Orca's commands work
  without Write was never tried (roadmap C23).
- **The agent as a Linear app with its own identity.** Still the better end state. Whether
  Orca can use such an identity is not known (C25).

## Learnings

- Which connection a sandbox's `orca linear` uses was an open question (C22). Answer: its
  own. `orca host list --json` inside the sandbox shows one host, "this machine".
- The agent obeyed the old wording to the letter: it wrote in its report that it could
  write to Linear and had not, because `AGENTS.md` forbade it. The agreement is what agents
  go by, so it has to be right.
