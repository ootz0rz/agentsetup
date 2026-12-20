# Tracking model: read from the repos, never copy

_2026-12-20 · Part decided by H, part proposed. The proposed part must not be built on._

_Updated 2026-12-20: H chose a self-hosted tracker. The principles under "Decided by H"
stand. The GitHub proposal under "Proposed by Claude" is not being pursued. See
[2026-12-20-self-hosted-tracker.md](2026-12-20-self-hosted-tracker.md)._

## Context

H asked for a task site that is free and easy. He liked the depth of the other agent's
board schema (11 stages, many fields) and wanted it readable at a glance.

The first wizard built this: one GitHub Project, "Engineering HQ", as the board for all
repos, with an 11-option Status column and custom fields. A Project on a personal account
cannot be reached by a fine-grained token, so agents could not move their own cards. The
workaround was:

- agents put a `status:*` label on the issue
- a GitHub Actions workflow in each repo copied the label onto the board's Status column
- the workflow used `BOARD_TOKEN`, a classic token with `project` and `repo` scopes

H raised three objections on 2026-12-20:

1. The token. "isn't that board token too broad??" A classic token with `repo` scope
   reaches every repo on the account.
2. Other hosts. A repo on Bitbucket has no GitHub Actions, so the sync would not exist there.
3. The model itself. "Wait what are we even syncing... are we creating two sources of
   truth? ... This seems like the wrong approach too. I'd rather have some sort of solution
   that lets me view the tasks from multiple boards at one time by having it READ from all
   those repos, instead of COPYING from them all. But then also let me edit directly on
   those repos. This would be a tool just for me to use for overview/management...
   individual agents then only need to care about their own github repo."

## Decision

**Decided by H:**

- Status is not copied from issues to a board. The label-sync workflow and `BOARD_TOKEN`
  are rejected.
- Each repo's issues are the only place a task lives.
- H's overview reads from the repos. Edits made from it land on the repos.
- An agent deals only with its own repo.

**Proposed by Claude, not yet agreed:**

- Status, fields and type live on the issue itself, using GitHub's issue statuses, issue
  fields and issue types.
- Each repo shows its issues as a board. H's cross-repo view is the issues dashboard with
  saved searches, and optionally one Project with GitHub's own status sync turned on.
- The 11 stages fold into GitHub's 7 statuses, with "needs H" marked separately.

Detail: the appendix at the end of this record. `architecture.md` section 5 now describes Linear.

## Why

- A board holds references to issues, so the issues were never duplicated. What was
  duplicated was the stage: once as a label on the issue, once in the board's Status
  column, with a workflow and a broad token to keep them in step. H's objection goes to
  exactly that.
- GitHub now stores the stage on the issue. Issue statuses arrived in public preview on
  2026-11-23, and issue types and fields reached personal accounts on 2026-11-11. With the
  stage on the issue, an agent can set it with its one-repo token, and nothing needs
  copying.
- H confirmed on 2026-12-20 that his account has all three: the status menu when creating an
  issue in `agentsetup`, and Issue types and Issue fields under Settings, Planning.

## Alternatives

- **Label sync by workflow** (the first design). Rejected by H: a second copy of the stage,
  and a token that reaches everything.
- **A fine-grained token for the board.** Not possible: fine-grained tokens cannot reach a
  Project owned by a personal account.
- **An organisation.** A Project owned by an organisation accepts a narrower token. H wants
  to stay on the personal account for now, and it would still leave two copies of the stage.
- **`gh-dash`**, a terminal dashboard reading issues across repos. Parked as a fallback for
  the overview.

## Learnings

- 2026-12-20: The first design worked around a limit GitHub had removed four weeks earlier.
  The changelog was not checked before designing. The rule "check what the tool does today
  before designing around a limit" in `CLAUDE.md` comes from this.
- 2026-12-20: The broad token was first described to H as only "a second token". Its reach
  was spelled out later. A token's reach belongs in the first sentence about it.
- 2026-12-20: Putting the stage on the issue removes a lock the first design had. "Ready,
  only H can set it" worked because agents could not reach the board. An agent's token can
  set any status on its issues.
- 2026-12-20: H's status menu shows a Draft status that GitHub's status page did not list
  in the copy read. Unknown; roadmap C3.
- 2026-12-20: GitHub has one switch for writing to issues. A token that may comment may
  also edit, and may delete artifacts for good. H on hearing this: "Hmm this isn't good. Are
  we using the wrong tool for the job then?" Two routes came out of it: keep GitHub and give
  agents read-only access to issues, or self-host a tracker whose roles separate commenting
  from deleting. H: "I don't mind self-hosting a tasks solution as well". Neither is chosen.
  See [replacing-docs-with-tasks.md](../replacing-docs-with-tasks.md#route-2-a-self-hosted-tracker).
- 2026-12-20: The wizard, `templates/board-sync.yml` and `README.md` still implement the
  rejected design. They are to be revised in roadmap phase 6, after the proposal is agreed.

## Appendix: the GitHub proposal as it stood on 2026-12-20

_Moved here from `architecture.md` section 5 when Linear was chosen. Kept for the record; not current._

H rejected the first design on 2026-12-20. Record:
[decisions/2026-12-20-tracking-model.md](2026-12-20-tracking-model.md).

**The tracker is being re-chosen.** On 2026-12-20 H set the requirement that it must be one
Orca's task list can read, with self-hosting optional
([decision](2026-12-20-orca-native-tracker.md)). Orca reads GitHub, GitLab, Linear
and Jira. Linear is the front-runner (roadmap H14;
[reasoning](../replacing-docs-with-tasks.md#after-h-put-orca-first)). What follows describes
GitHub issues and is the fallback. This section will be rewritten once a tracker is chosen.

**The rule the design must meet** (H's, settled): each repo's issues are the only place a
task lives. H's overview reads from the repos and edits land on the repos. Nothing is
copied. An agent deals only with its own repo.

**Proposal: let the issue carry everything.**

| Need | How |
|---|---|
| Where a task stands | The issue's own status |
| Priority, effort, dates, risk, approval | Issue fields, defined once on H's account |
| Kind of work | Issue type: Task, Bug, Feature |
| An agent updates its task | Sets status and fields on the issue, in its own repo, with its own token |
| A board for one project | The repo's saved view in board layout, grouped by status |
| H's view across projects | The issues dashboard: saved searches across all repos, filtered by status |
| A cross-project kanban, if wanted | One Project with "Sync with issue status" on. GitHub keeps it in step; H uses it in the browser; no token, no agent |

Status moves largely by itself. Opening a draft pull request linked to the issue sets In
progress. Marking it ready sets In review. Merging it closes the issue.

**What this removes from the wizard:** the status labels, the board-sync workflow, the
`BOARD_TOKEN` secret, any job on the desktop, and the custom fields on the board.

**How the other agent's 11 stages would fit 7 statuses** (not agreed):

| Stage in the 11-stage schema | Where it would go |
|---|---|
| Backlog | Backlog |
| Ready | Todo. H sets it to hand a task to an agent |
| Discovery, Planning, In Progress, QA / Verification | In progress |
| PR Review | In review |
| Done | Done |
| Cancelled | Not planned |
| Blocked, Needs Human Decision | Not a status. A separate marker on the issue: a label, a field, or assigning it to H |

**What is not known yet.** Each is a line in the [roadmap](../roadmap.md) check list.

- Whether the agent's fine-grained token can set status. The docs name people, Apps and
  Actions, and do not mention personal tokens.
- What the Draft status in H's menu does.
- Whether the history shows who changed a status.
- Whether the dashboard can show a board, or only lists.
- Whether Orca and the phone app show status.

**What is lost against the first design.** "Ready: only H can set it" was enforceable there,
because agents could not reach the board. Here the agent's token can set any status and any
field. Approval becomes a convention, not a lock.

**Status of the feature itself:** public preview, may change.
