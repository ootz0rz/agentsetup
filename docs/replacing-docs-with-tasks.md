# Replacing a project's `docs/` system with the task system

_Last updated: 2026-12-20 · Status: analysis for discussion. Nothing here is decided._
_**Tracker chosen 2026-12-20: Linear.** The sections below were written while GitHub issues
and then self-hosted trackers were being considered; they are kept as the reasoning that led
there. The job-by-job table still needs redoing for Linear (roadmap phase 5)._
_Two answers to gaps 2 and 4 are set out near the end:
[Route 1](#variant-agents-read-issues-and-write-only-to-git), staying on GitHub with agents
read-only on issues, and [Route 2](#route-2-a-self-hosted-tracker), a self-hosted tracker._

H's aim: "My real goal is to eventually be able to replace a lot of what the /docs system in
lotus repos does, with this task system that we're setting up. So would be good to
understand what would still be missing as we transition and what our options are there."

This looks at what `lotus-workspace/docs/` does today, which of those jobs GitHub issues can
take over, what would be missing, and the ways to make the move.

## Short answer

About half of what `docs/` does is **tracking**: what is done, what is next, what was agreed
for this piece of work, what happened while doing it, how to hand it to the next agent.
Issues can take all of that, and do several of those jobs better than files.

The other half is **canon**: standing rules, reference, and the content the project ships.
That stays in the repo. Agents load repo files by themselves; nothing loads an issue for
them.

Two things would be newly missing and need a decision:

1. **Protection.** Everything in `docs/` is covered by git history, which is exactly what H
   asked to protect. Nothing on an issue is. The agent's token can edit issues and
   permanently delete artifacts.
2. **Who did it.** On GitHub the agent acts as H. An approval written on an issue cannot be
   told apart from one the agent wrote.

## What `lotus-workspace/docs/` does today

Read from H's clone on 2026-12-20.

| Job | Where it lives | Kind |
|---|---|---|
| "Read these first" index and working rules | `CLAUDE.md` | Canon |
| What we are building and the hard requirements | `docs/project.md` | Canon |
| Standing conventions, including the theme freeze | `docs/guidelines.md` | Canon |
| Every design decision | `docs/design-bible.md` (35 KB) | Canon |
| How to deploy | `docs/deploy-hostinger.md` | Canon |
| The process: gates, checklists, review pauses | `docs/phase-workflow.md` | Canon, with tracking inside it |
| What is done, in progress and next, linking each phase's plan and retro | `docs/roadmap.md` | Tracking |
| The plan agreed before building, frozen at approval | `docs/phases/` (20 files) | Tracking |
| What was decided and learned while building, kept live | `docs/retros/` (27 files, one of 88 KB) | Tracking, with canon inside it |
| Hand-off notes for an agent picking up mid-phase | `docs/phases/phase-17-agent-starter*.md` | Tracking |
| A dated log of SEO changes, each with a result filled in later | `docs/seo/` | Tracking |
| Mockups and exports made along the way | `docs/artifacts/` | Tracking |
| The copy and build notes for each page | `docs/content/` | The product itself |

Signs in the repo that the tracking half strains as files:

- The roadmap drifted. Phase 16 records the launch "retroactively" because the file had not
  kept up.
- Roadmap entries 7 and 8 have grown into long paragraphs of sub-status, because a file has
  nowhere else to put it.
- The hand-off notes say that if they and the retro disagree, the retro wins. A snapshot
  that needs that warning is a copy going stale.
- One retro reached 88 KB because it is doing four jobs: decision log, sign-off ledger, ship
  log and lessons.

## What the task system offers

| Building block | State |
|---|---|
| Issue status, moved automatically by pull requests | Public preview. On H's account |
| Issue types (Task, Bug, Feature) and issue fields | Generally available. On H's account |
| Sub-issues: a parent issue with child issues and a progress count | Generally available since 2025. Not tried on H's account |
| "Blocked by" links between issues | Exists. Not tried on H's account |
| Board view per repo; saved searches across repos | Preview / available |
| Issue artifacts: named Markdown, plan, link or HTML attached to an issue, with a version kept for every edit | Generally available since 2026-12-10. Not tried |
| Pull request artifacts: Markdown or HTML tied to a commit, such as before-and-after screenshots | Public preview since 2026-12-15. Not tried |
| Issue forms and pull request templates: fixed sections and checklists | Long-standing |

Sources and details are in [facts.md](facts.md).

## Job by job

| Job | In the task system | Verdict |
|---|---|---|
| What is done, in progress, next | Issue status. A phase is a parent issue; its slices are sub-issues. The repo's board is the view | **Moves.** Status cannot drift from the work, because pull requests move it |
| Step-by-step progress inside a phase | Sub-issues, or a checklist in the issue | **Moves** |
| The plan agreed before building | A plan artifact on the phase issue | **Moves, with a catch.** Every edit is kept as a version, which is better than "never edit this file". But nothing stops an agent editing or deleting it. See gap 2 |
| Decisions and lessons during the work | Comments and artifacts on the issue, next to the pull requests they concern | **Moves, with a catch.** A decision that becomes a standing rule must still be written into a repo file. See gap 1 |
| Hand-off to the next agent | The issue itself: description, plan, comments, linked pull requests | **Moves, and improves.** There is no snapshot to go stale |
| Review hand-off: "what to check", render proof | The pull request description, with screenshots as pull request artifacts. The In review status is the pause | **Moves.** Depends on a preview feature |
| A dated log with a result filled in later | One issue per change. A Target date field marks when to look again. Closed issues are the log | **Moves** |
| Mockups for the design gate | An HTML artifact on the issue | **Possible. Untested**: size limits, fonts and images, and the preview sandbox are unknown |
| Checklists from the process doc | Issue form and pull request template | **Moves** |
| The process itself: how we work, which gates apply | — | **Stays in the repo** |
| Standing rules | — | **Stays in the repo** |
| Reference: project, design bible, runbooks | — | **Stays in the repo** |
| Page copy and build notes | — | **Stays in the repo.** It is the product, and it should be reviewed as a diff |
| The index | `CLAUDE.md`, shorter, plus one new line: read your issue and its artifacts first | **Stays** |

## What would be missing

### Gap 1. Agents do not read issues unless told

Claude Code loads `CLAUDE.md` when it starts. Nothing loads an issue, its comments or its
artifacts. A rule that lives only on a closed issue from three months ago will not be seen.

- **Option:** the repo's instructions say: before starting, read the issue, its artifacts
  and its linked pull requests. One `gh` command does it.
- **Option:** when a decision becomes a standing rule, the same pull request writes it into
  the repo's canon. The issue keeps the discussion; the file keeps the rule.

### Gap 2. Issues are outside the repo's protection

H's requirement is that a rogue agent cannot destroy history, "as there is always history to
fall back on". That holds for git. For issues:

- The agent's token has Issues write. It can edit and close any issue in its repo.
- It can delete artifacts. Deletion is permanent and takes the version history with it.
- Whether it can delete comments and whole issues has not been tested (roadmap C5).
- There is no ruleset for issues and no second copy.

The more that moves from `docs/` to issues, the more sits outside the one protection H asked
for.

- **Option:** records that must not be lost stay in git. The approved plan and the final
  decision are committed when the work closes; the issue holds the live version until then.
- **Option:** a nightly one-way export of issues and artifacts to a place no agent can
  reach, alongside the planned nightly `git pull`. This is a copy, which H has objected to
  for the board. The difference is that nothing reads from it: it is a backup, not a second
  place to look. H decides whether that distinction is acceptable (roadmap H6).
- **Option:** accept it. An agent that wipes its issues loses the tracking, not the code.

### Gap 3. Seven fixed statuses

There is no Blocked, no Needs Human Decision, no QA. GitHub staff have said customising the
list will come later, tied to team-level ownership.

- **Option:** keep status for the stage, and mark "needs H" separately: a label, a field,
  or assigning the issue to H.
- **Option:** use "blocked by" links for an issue waiting on another issue.

### Gap 4. On GitHub the agent is H

The agent's token belongs to H's account. Comments, status changes and pull requests made
by the agent are recorded as H. Two consequences:

- An approval on an issue proves nothing. The agent could have set it.
- The first design had a real lock: "Ready, only H can set it", because agents could not
  reach the board. With status on the issue, that lock is gone.

A third-party comment suggests status changes may not appear in the issue history at all.
Not tested (roadmap C4).

- **Option:** accept it as a convention. This fits what H has said: commits and pull
  requests landing unreviewed is fine.
- **Option:** give agents their own GitHub identity, a second account added to each repo or
  a GitHub App. Their actions would then be labelled as theirs. Not yet looked into; it
  changes the token setup.
- **Option:** put the lock at the merge instead: a ruleset that requires a pull request and
  H's approval before anything reaches `main`. This depends on the previous option. While
  the agent acts as H, GitHub sees H as the author of every pull request, and an author
  cannot approve their own. It would also mean work no longer lands without H.

### Gap 5. The readable story

`roadmap.md` reads top to bottom as the story of the project. A board shows state, not
story.

- **Option:** the phase issue's description is the story for that phase.
- **Option:** produce an overview on demand from the issues when one is wanted, and do not
  keep it as a file.

### Gap 6. Preview features

Issue status, repo boards and pull request artifacts are public previews. GitHub says they
may change. One behaviour already has: syncing with Projects went from on by default to off
by default 17 days after launch.

- **Option:** rely only on status plus the generally available parts, and treat the rest as
  a bonus.

### Gap 7. Tied to GitHub

`docs/` travels with a clone and works on any host. Issues do not. When a repo lives on
Bitbucket, this system does not come along.

- **Option:** defer, as H has for non-GitHub repos generally.

### Gap 8. No review step for edits

A change to a doc arrives as a diff in a pull request. A change to an issue just happens.
Issue descriptions and comments keep an edit history, but nobody is asked to look.

- **Option:** this is one more reason to keep canon in the repo.

## Variant: agents read issues and write only to git

_Added 2026-12-20, after H read gaps 2 and 4._ On gap 2, H: "Hmm this isn't good. Are we
using the wrong tool for the job then?" On gap 4: "Not as critical but would be nice to know
where changes come from".

The gap comes from one choice: giving the agent's token Issues write. GitHub has no setting
between "cannot write to issues" and "can edit and delete on them". So the proposal is to
give the agent **Contents write, Pull requests write, Issues read**.

| | With Issues write (the earlier plan) | With Issues read (this variant) |
|---|---|---|
| Agent reads its task, fields, status, attached plans | Yes | Yes |
| Agent edits or closes an issue, changes status or fields | Yes | No |
| Agent deletes an artifact or a comment on an issue | Yes | No |
| Status moves as work progresses | Agent sets it, or GitHub does | GitHub does, from the linked pull request |
| An approval seen on an issue is really H's | Cannot tell | Yes. Only H and GitHub can write there |
| Agent comments on an issue or files a follow-up issue | Yes | No. It reports in its pull request |

What it gives:

- **Gap 2 closes for issues.** Everything H keeps on an issue is out of the agent's reach.
- **Gap 4 closes for issues.** Anything on an issue was written by H or by GitHub. Anything
  in a commit or pull request came from the agent. Where a change sits says who made it.
- **The lock comes back.** "Ready, only H can set it" holds again, and so does any approval
  H records on the issue.
- The agent's plan and notes become commits in its pull request. Once merged they are
  covered by the ruleset.

What it costs:

- Agents cannot comment on issues, tick checklists, or file follow-up issues. They list
  follow-ups in the pull request and H turns them into issues.
- Pull request conversations stay within the agent's reach, including deleting comments
  there. Anything worth keeping from one is committed or noted on the issue.
- Inside a pull request thread H and the agent still both appear as H. A fixed signature
  line on agent comments, and the agent's git identity on commits, cover this by convention.
  A real separate identity is a later step: a GitHub App fits (its actions show as a bot,
  with the same fine-grained permissions), at the cost of a helper on the desktop to renew
  its one-hour tokens. A second account does not fit: on a personal account's repos it
  would need a classic token, which cannot be limited to read-only issues.

What must be tested first (roadmap C14, C15):

- That Pull requests write does not let the token write to a plain issue. GitHub's
  reference accepts either Issues write or Pull requests write for comment endpoints and
  does not say where the second applies.
- That a pull request opened with this token still links to its issue and moves its status.

This variant is called **Route 1** below.

## Route 2: a self-hosted tracker

_Added 2026-12-20._ H, while Route 1 was being written up: "Note: I don't mind self-hosting
a tasks solution as well".

Route 1 makes GitHub safe by taking writing away from agents. The other way out is a tracker
that separates "may comment" from "may delete", which GitHub and the forges modelled on it
do not. Several self-hosted trackers do. What that buys, beyond closing gap 2:

| Need | Route 1: GitHub, agents read-only on issues | Route 2: self-hosted tracker with per-action roles |
|---|---|---|
| Agents cannot destroy task records | Yes, by having no write access | Yes, by a role without delete |
| Agents can comment on tasks and file follow-ups | No | Yes |
| Who made a change (gap 4) | By where it sits: issue or pull request | By account. Each agent has its own |
| "Only H can set Ready" | Yes | Yes, enforced: allowed status changes are set per role |
| The 11 stages and the full field list (gap 3) | No. Seven fixed statuses | Yes. Statuses and fields are yours to define |
| History to fall back on | For git. Issues depend on GitHub | For git, and for tasks: the database is on H's disk and can be dumped nightly where no sandbox can reach |
| Repos outside GitHub (gap 7) | No | Yes. The tracker does not care where code lives |
| Status follows pull requests by itself | Yes | Not established. Pull requests can be linked and shown on the task |
| One view across projects, nothing copied | Yes | Yes. One instance holds every project |
| What H runs and maintains | Nothing | A service on the desktop: updates, backups, access over Tailscale |
| What an agent needs | Its GitHub token | Its GitHub token, plus a tracker login and a network allowance from the sandbox |
| Feature stability (gap 6) | Public preview | Mature products |

Candidates, from documentation read on 2026-12-20. **None has been tried.** Sources in
[facts.md](facts.md#self-hosted-trackers).

| Tracker | Fit | Concern |
|---|---|---|
| **OpenProject** (open source) | Comment, change status, edit and delete are separate permissions. Status changes allowed per role. Links GitHub and GitLab pull requests. Its own MCP server | The heaviest to run. Whether pull requests can move status is not established |
| **Redmine** (open source) | The same separation of permissions and per-role status rules. Light | Dated interface. A board needs a plugin |
| **YouTrack Server** (free up to 10 users) | Delete is its own permission; deleted comments can be restored. Official command-line client for agents | Proprietary. Every agent account counts against the 10 |
| Plane (open source) | Modern interface, official MCP server | Whoever creates a task can delete it. Roles are coarse |
| Forgejo, Gitea | A forge H would host | The same permission model as GitHub. No gain |

### Candidates after H chose Route 2

_Added 2026-12-20._ H: "I want to go with Route 2. Plane seems to be the most modern
solution." He also raised AgentRQ, asked what other modern agent-oriented trackers exist,
and added that it should work well with Orca "ideally...but not a hard requirement".

**Orca first, because it affects every candidate.** Orca's task list reads from GitHub,
GitLab, Linear and Jira only. A plugin route for other trackers is an open pull request with
no maintainer reply. So with any tracker below, agents in Orca worktrees would reach it
through MCP, and H would use the tracker's own web page. There would be no native "create a
worktree from this task". The one self-hostable tracker Orca reads natively is GitLab.

Three kinds of tool turned up:

1. **Trackers that agents connect to.** Plane, It's a Plan. These fit beside Orca.
2. **Trackers that also launch the agents.** Multica, AgentRQ, Paperclip. These overlap
   with Orca, which already launches agents here (roadmap H15).
3. **Tasks kept as files in the repo.** Beads, Backlog.md and similar. This is close to what
   `docs/` already is, and is not Route 2.

| | Plane, Community edition | It's a Plan | Multica | AgentRQ |
|---|---|---|---|---|
| Kind | Tracker | Tracker, with an optional runner | Board plus agent launcher | Live supervisor of agents |
| Agents cannot delete H's tasks | Yes. A member deletes only what it created | Not stated | Not checked | Yes. Workspace agents have no delete |
| Each agent its own identity | Yes. Unlimited accounts | Yes. Agents are project members | Yes. Agents have profiles | One token per workspace |
| H's own stages | Yes | Yes | Not checked | No. Fixed statuses |
| Custom fields, free | No. Paid | Yes | Not checked | No |
| Approval rules | No. Paid | Not stated | Not checked | Live permission prompts |
| Status follows pull requests | No. Paid | Yes, including Bitbucket | Links pull requests; not Bitbucket | No |
| Plans and docs with history | Pages; description versions | Docs with revisions and locks | Not checked | Notes expire after 30 days |
| Phone | Browser only. The app needs the paid edition | Not stated | iOS from source only | Home-screen web app |
| Age and licence | Mature. AGPL | New in 2026, one main author. AGPL | Large. Source-available | Small. AGPL |

Also looked at:

- **Simple Issue Tracker** has the design closest to our requirements: an agent's status
  change waits for a person's approval, and each issue's history can be reverted. It had 2
  stars and 43 commits when read. Too young to depend on.
- **Vibe Kanban** lost its company in April 2026. **Paperclip** is an orchestrator.
- **GitLab**, self-hosted, is the Orca-native option: deletion is kept to two roles and bot
  accounts are free. It is the least modern to use.
- **OpenProject, Redmine, YouTrack** from the table above remain the mature fallbacks.

Reading of the two front-runners:

- **Plane** is the safe and pleasant choice, and its free edition protects H's records. It
  leaves out four things on our list: custom fields, approval rules, pull request linking
  and the phone app.
- **It's a Plan** covers more of the list for free than anything else found. It is months
  old and rests on one author, and its delete rules are undocumented.

Proposed next step: install both on the desktop and run the same script on each
(roadmap C20). Not agreed.

### After H put Orca first

_Added 2026-12-20._ H: "Ok we don't HAVE to self-host, but it sounds like getting things
working with Orca's task manager is higher priority." He is willing to pay for his own
seat, and asked whether every agent would need one too.

That narrows the field to what Orca reads: GitHub, GitLab, Linear, Jira. The self-hosted
candidates above drop out unless Orca's plugin route ships.

**Seats.** On Linear, no. Agents installed in a workspace are not billable users, and an
agent that works through H's own API key is H. The cost is H's one seat, or nothing on the
free plan up to 250 issues and 2 teams.

**How Linear meets the gaps:**

| Gap | Linear |
|---|---|
| 2. Protection | A key can be limited to read, create issues and create comments, so an agent can file and comment but not change or delete what exists. Deleted issues can be restored for 30 days. But the data is on Linear's servers, not H's disk |
| 3. Stages | Statuses are set per team, so H's own stages are possible |
| 4. Who did it | Through Orca's connection an agent acts as H. A separate identity means installing the agent as an app, which is free; whether Orca can use that is not known |
| 6. Stability | A mature product |
| 7. Other hosts | GitHub and GitLab integrations. Bitbucket is unclear |
| Status follows pull requests | Yes, done by Linear's GitHub integration, so the agent's key does not need Write for it |
| One view across projects | Yes. One workspace, one team per repo |
| Agent confined to its project | By limiting its key to one team. Team counts are capped by plan: 2, 5, unlimited |

**What has to be tried before relying on it** (roadmap C22–C26): that a sandbox can hold
its own limited Linear key and Orca's task list and agent commands still work with it.
Orca's documented agent commands create and update issues; if they need update rights, the
agent's key needs Write, and then the 30-day restore is the safety net, not the key.

Open before Route 2 can be judged:

- Where it runs on the desktop, and on which drive (ties in with roadmap H1).
- Whether a sandbox can reach it.
- How H sees it from Orca and the phone.
- Whether the "free and easy task site" H first asked for survives a tracker of this weight.

## Options

**A. Split by job.** Tracking moves to issues. Canon and content stay in the repo. When a
decision becomes a standing rule it is written into the repo in the same pull request.

- Gains: no roadmap to maintain; no hand-off snapshots; plans and logs sit next to the work.
- Costs: gaps 2 and 4 apply to everything that moves. Two places to look, by design.

**B. Issues first, with a backup.** As A, but plans and decisions also stay on issues for
good, and a nightly export covers gap 2.

- Gains: the least in `docs/`. The closest to H's stated aim.
- Costs: a backup job to run and trust. Standing rules still need a home agents load, so
  `docs/` does not reach zero.

**C. Keep `docs/` as it is; issues carry status only.** Plans, retros and logs stay as files.

- Gains: nothing new to trust. Everything stays inside git's protection.
- Costs: the plan and retro files keep growing, and the roadmap file either stays (and can
  drift from issue status) or is dropped.

**Where I lean:** option A. The route is decided: H chose Route 2 on 2026-12-20, with
Route 1 as the fallback if no tracker passes a trial. On the tracker, see the candidates
section above. This is a recommendation for discussion, not a decision.

## A way to try it without committing to it

Run one real piece of work under option A and leave the existing `docs/` untouched. The
first agent task for lotus, porting the dev environment into the sandbox, is a good
candidate: it is self-contained and needs a plan, a hand-off and a review. Afterwards,
compare the issue with what the phase plan and retro would have been, and decide.

## What this means for `agentsetup` itself

This repo's `docs/` follows the same pattern as lotus, so the same split applies. The
roadmap's to-dos could become issues on the `agentsetup` GitHub repo, which already shows
the status menu (roadmap H8). The decision records, architecture and facts would stay as
files.
