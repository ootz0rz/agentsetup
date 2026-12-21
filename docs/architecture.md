# Architecture

_Last updated: 2026-12-20_

The design of the platform. Every section is marked:

- **Settled**: agreed with H. The reasoning is in [decisions/](decisions/README.md).
- **Proposed**: put forward, not yet agreed. Nothing may be built on it.
- **Open**: no proposal yet, or waiting on an answer.

"Settled" means the decision is made. It does not mean it has been tried: almost nothing
here has run yet. What has and has not been checked is in [facts.md](facts.md).

## Overview

```
MacBook (Orca) ───┐
                  ├── Tailscale ──► Windows desktop, always on
Android phone ────┘                   │
                                      ├── sbx sandbox: first project (lotus-workspace)
                                      │     its own clones of the project's repos, Claude Code,
                                      │     its own Docker daemon, no host folders
                                      ├── sbx sandbox: next project
                                      └── ...

github.com, H's personal account
  one or more private repos per project: code, branches, pull requests
  agentsetup (this repo): no agent can reach it

linear.app: the tasks. Agents hold no key to it
```

## 1. Where agents run. Settled

- One sandbox per project, on the desktop, created by `sbx`. A project with several repos
  has them all in the one sandbox (H, 2026-12-20).
- No host folder is attached. The repo is cloned inside the sandbox, at
  `/home/agent/workspace/<repo>`. The agent cannot see H's files because none are there.
- Claude Code is the agent. Codex can be added to a sandbox later as a mixin.
- Starting size per sandbox: 8 CPUs, 16 GB memory. The desktop has 16 cores and 128 GB.
- The clone on the Windows side (`%USERPROFILE%\Workspace\_sbx\<repo>`) is H's own copy. No
  agent works in it. It doubles as the off-GitHub backup, see section 3.

## 2. What an agent can reach. Settled

- One fine-grained GitHub token per project, limited to that project's repos and no others.
- Permissions: Contents and Pull requests, read and write. Never Administration, Workflows
  or Secrets.
- The Issues permission was dropped on 2026-12-20. Tasks live in Linear (section 5), so an
  agent has no reason to touch GitHub issues. H: "yes we can switch to doing all task
  management in Linear for now".
- The token expires after 90 days. The wizard's `status` shows the date and `rotate` replaces it.
- H pastes the token into `sbx secret set github`. `sbx` keeps it on the host and adds it to
  requests through a proxy, so the token is not inside the sandbox.
- The wizard never reads or stores a token. No token is ever pasted into a chat.
- `agentsetup` is outside every agent token's reach. The wizard cannot see what was ticked
  on GitHub's token page, so since 2026-12-21 it asks the sandbox, after the clone, whether
  it can see this repo, and warns if it can. **On the first run it could:** H's token for
  `lotus-workspace` also covers `agentsetup`. H, 2026-12-21: "yea it was on purpose for
  now, it's fine". It is recorded in the project file, so the wizard notes it and does not
  ask. What it means: an agent in that sandbox can read this repo and push to it, and this
  repo has no rulesets (roadmap H40).
- **A Linear key, since 2026-12-21.** The Orca inside the sandbox holds a Linear connection
  made with a personal key from H's account: Read and Write, limited to the project's team.
  The agent reaches Linear only through `orca linear`. The key has to be treated as
  something an agent in that sandbox can use and may be able to read. What the agent may do
  with it is section 5.
- **Network.** Outbound requests pass through `sbx`'s proxy, which refuses hosts that are
  not allowed. The wizard allows `api.linear.app` for every sandbox, plus the hosts in the
  project file.
- **Orca's skills are not access.** They are instructions in `sbx`'s shared store. The
  `orca` program is in the sandbox with or without them, and reaches only that sandbox:
  `orca host list --json` there shows one host
  ([decision](decisions/2026-12-21-orca-skills.md)).
- `sbx` must hold no **global** GitHub secret on the desktop. A sandbox that has no token
  of its own falls back to the global one, which would hand an agent whatever that token
  reaches. Found in Docker's docs on 2026-12-20 ([facts](facts.md#docker-sandboxes-sbx)).
  The wizard checks for one in `machine` and before creating a sandbox, reports it, and
  leaves removing it to H. Whether H's desktop has one is not known (roadmap C32).

**Open point: on GitHub the agent is H.** The token belongs to H's account, so every issue
comment, status change and pull request the agent makes is recorded as H. Commits carry the
agent's git identity (`agent@sandbox.local`), but nothing else does. This matters once
issues hold decisions and approvals, see [replacing-docs-with-tasks.md](replacing-docs-with-tasks.md)
gap 4. Giving agents their own GitHub identity (a second account or a GitHub App) has not
been discussed.

## 3. Protecting the repo. Settled

H's requirement: a rogue agent must not be able to rewrite history or delete everything.
Commits and pull requests landing unreviewed is acceptable.

| Layer | What it stops |
|---|---|
| Token limited to one repo, no Administration | Deleting the repo, changing its rules, touching other repos |
| Ruleset on the default branch: no deletion, no force push, nobody exempt | Rewriting or deleting `main` |
| Ruleset on all tags: no update, no deletion, nobody exempt. Added 2026-12-20 on H's yes ([decision](decisions/2026-12-20-tag-protection.md)) | Moving or deleting a release tag. For a repo that goes live from a tag, that is the live site |
| A nightly `git pull --ff-only` into the Windows clone | Loss of history even if GitHub's copy is damaged. A rewritten `main` makes the pull fail, which is also the alarm |

Not covered:

- **Branches other than the default.** An agent can delete or force-push them.
- **New tags.** An agent's token can still create a tag. Blocking that would block H too,
  since the agent works under his account. H deploys `lotus-workspace` by checking out a
  tag he chose, so a tag he did not make is not served unless he checks it out.
- **Merging without approval.** An agent may merge once H approves (section 7). Nothing on
  GitHub holds it to that. H accepted unreviewed commits landing when the protection was
  designed; history on the default branch stays intact either way.
- **Everything that is not git.** Tasks live in Linear (section 5). What protects them there
  is different: an agent holds no Linear key, or one that cannot change or delete, and a
  deleted issue can be restored for 30 days. There is no copy on H's disk unless one is
  added (roadmap H16).

## 4. Reaching it remotely. Settled in outline, not tried

- Tailscale is the only way in. Nothing is exposed to the internet.
- `sbx setup ssh` gives each sandbox the host name `NAME.sbx`, usable from the desktop only.
- Orca on the desktop adds each sandbox as an SSH target.
- The Mac's Orca connects to the desktop's Orca. The phone uses Orca Mobile.

**The risk:** nobody has confirmed that the Mac's Orca can drive a sandbox that is an SSH
target of the desktop's Orca. This is the first thing to try once a sandbox is connected.
If it fails, the fallback is SSH from the Mac to the desktop over Tailscale and onward.

## 5. Tracking work. Linear

**Settled (H, 2026-12-20):**

- Tasks live in Linear. H is on the Free plan for now and will move to Basic when needed:
  "I'm using free Linear plan from now until we need to upgrade". Free allows 250 issues
  and 2 teams.
- One team for all projects to begin with. A team per project stays an option.
- The rule from the first rejected design still holds: one place for tasks, nothing copied.
- **Two tools, two jobs.** Orca tells H when an agent needs him. Linear is the record of
  the work: what is planned, in progress and finished. H: "I like having ORCA tell me when
  an agent needs me, and then Linear is just the source of truth for work we're doing,
  finished, etc.."
- Six stages, moved by H and by Linear's pull request rules. Agents start with no Linear
  key. Detail under "Stages" below.

Records: [tracking model](decisions/2026-12-20-tracking-model.md) ·
[self-hosted tracker](decisions/2026-12-20-self-hosted-tracker.md) ·
[Orca-native tracker](decisions/2026-12-20-orca-native-tracker.md).

**Why Linear:** Orca reads it natively, on the desktop and on the phone. Agents need no
seats. A key can be limited by permission and by team. Status follows pull requests.

**As set up by H on 2026-12-20:** workspace `hardeepme`; team "AI Agents"; project
[Lotus Wellness Center Website](https://linear.app/hardeepme/project/lotus-wellness-center-website-04f87cd116dd/overview);
Linear's GitHub integration connected to `lotus-workspace`.

**A project is not a repo** (H, 2026-12-20). A Linear project has at least one repo and may
have several, such as a backend and a frontend. Tasks may be told apart by repo, and one
feature can span both.

**Proposed, not agreed:**

| Need | How |
|---|---|
| A project's tasks | One Linear project per product, inside the one team |
| Which repo a task is for | A label, used only in projects with more than one repo |
| A feature that spans repos | **Agreed by H, 2026-12-20** ("One PR per repo makes sense to me too. But maybe a different issue in Linear, sub issues per repo?"). A parent issue with one sub-issue per repo. Each sub-issue is one agent task, one worktree and one pull request, in one repo. So one issue never has two pull requests. Linear can mark the parent Done when all its sub-issues are; that setting is off on H's team |
| H's own key, in Orca on the Mac | Read and Write, not Admin, limited to the team. One key per place, so each can be revoked alone |
| Stages | The team's statuses, defined once and shared by every project |
| H's view across projects | The team's board and views, in Linear or in Orca's task list |
| Status moves by itself | Linear's GitHub integration moves an issue as its pull request opens and merges. No agent key is involved |
| GitHub issues | Not used. Linear's two-way sync of GitHub issues stays off; it would make a second copy |
| What an agent holds | **Since 2026-12-21:** Linear access through the Orca in its sandbox, with a key from H's account limited to the team, Read and Write. Before that: no key, on the belief that Orca puts the task into the agent's prompt. It puts in only the id and the link |
| What an agent might hold later | Its own identity as a Linear app, limited to read, create issues and create comments |
| The agent's GitHub token | Contents and Pull requests only. The Issues permission is no longer needed (section 2) |

### Stages and what an agent may do in Linear

**Changed 2026-12-21** ([decision](decisions/2026-12-21-agents-read-linear.md)). What
follows under this heading was agreed on 2026-12-20 with "no Linear key for agents" as the
starting point. The first real run showed an agent cannot read its task without access, and
H decided: "I want the agent to be able to read the issue and control it, by itself." So
the third row of the first table below is where things now stand, with these limits agreed
by H:

| The agent may | The agent may not |
|---|---|
| Read its issue and its comments | Delete or archive anything |
| Comment on its issue | Change another issue that it did not create |
| Create follow-up issues | Rewrite a description H wrote |
| Set its issue's status where no pull request event will | |

The six stages and what moves them are unchanged: in the normal flow the pull request moves
the issue and the agent leaves the status alone. The limits are an agreement in
`AGENTS.md`, not a Linear permission, and in Linear the agent is still H.

_Proposed 2026-12-20 and agreed by H the same day: the first row of the table, six stages,
no Linear key for agents._ A stage is only useful if something can set it. Status can be
moved by H, by Linear's pull request rules, or by an agent whose key has Write. So the
stage list follows from the agent's access.

| Agent's access in Linear | What moves status | Stages that work | What it costs |
|---|---|---|---|
| None | Pull request rules and H | Backlog, Ready, In Progress, In Review, Done, Canceled | Nothing. The agent asks its questions in the pull request |
| File and comment only | Pull request rules and H | The same six | Nothing more. The agent can also comment on the task and file follow-ups for H to accept. With a key from H's account these do **not** notify H; see below |
| Change issues too (Write) | The agent as well | All 11 of the earlier schema, including Planning, Blocked, Needs Human Decision and QA | The agent can edit and delete. Linear's 30-day restore is the safety net, and "only H sets Ready" becomes a convention |

How the six would move:

| Stage | Set by |
|---|---|
| Backlog | H, when a task is parked |
| Ready | H, to hand a task to an agent |
| In Progress | Linear, when the agent opens a draft pull request |
| In Review | Linear, when the pull request is marked ready |
| Done | Linear, when the pull request merges |
| Canceled | H |

**How H knows something needs him** (H asked, 2026-12-20). Not from a Linear status, with
six stages. Two signals:

| When | Signal | Where |
|---|---|---|
| An agent stops mid-task for a question or a permission | Orca marks the worktree "Needs You", sends a desktop notification and alerts the phone | Orca |
| The work is ready | The issue moves to In Review when the pull request is marked ready | Linear, and Orca's task list |

**Correction, 2026-12-20.** An earlier version of this section said an agent's comment
would reach H's Linear inbox. That is wrong when the agent uses a key from H's account.
Linear does not notify a person about their own activity, and with H's key the agent is H.
The same holds on GitHub. For Linear itself to notify H, the agent needs its own identity:
installed as a Linear app, which is free and takes no seat (roadmap C25).

**Agreed by H, 2026-12-20:** start with no Linear key for the agent. Orca says when an
agent is waiting; Linear shows the state of the work. Kept as later options: the agent as a
Linear app with file-and-comment rights, if H wants Linear to notify him or agents to file
follow-ups under their own name; and more stages, which need the agent to be able to change
issues.

Still to settle: the stage names. Proposed: keep Linear's own (Backlog, Todo, In Progress,
In Review, Done, Canceled), with Todo meaning "ready for an agent". And the pull request
rules on the team (Team settings, Issues, Rules). Under discussion on 2026-12-20:

| Rule | Proposed | Why |
|---|---|---|
| Draft opened | In Progress | The agent is working |
| Opened, or marked ready | In Review | The agent's way of saying "ready for H". It stands in for a review request, which an agent acting as H cannot make |
| Review request or activity | In Review | Harmless; fires once agents have their own GitHub identity |
| Ready for merge | No action | Needs an approval or checks. H cannot approve his own pull request and lotus has no checks |
| Merged | Done | |
| Closed without merging | No action | The work did not land, so the task is not done. H decides |

H's aim, which the table approximates: In Review means "waiting for my review" and nothing
else. The exact version needs agents to have their own GitHub identity (roadmap H7).

Proposed convention for agents: put the issue id in the branch name or the pull request,
not in commit messages. The "opened" rule covers commits too, and a commit that names an
issue might move it to In Review while the pull request is still a draft (roadmap C29).

**What one team costs.** Linear limits a key by team, not by project. With one team, an
agent's key reaches every project's tasks in it: it can read them all, and file or comment
anywhere. It still cannot change or delete. Moving a project into its own team later
restores the fence. Free allows 2 teams and Basic 5.

**Not known yet** (roadmap C22–C26):

- ~~Which Linear connection an agent's `orca linear` commands use in a sandbox.~~ Answered
  2026-12-20: the sandbox's own. The key is connected in Orca for the sandbox's host.
- Whether pull requests from two repos can link to the same Linear issue.
- Whether Orca's agent commands work with a key that lacks Write. They create and update
  issues; updating needs Write. With Write, the agent can also delete, and Linear's 30-day
  restore becomes the safety net.
- Whether Linear has custom fields, or H's field list becomes labels.

**Given up by choosing a hosted tracker:**

- The task data is on Linear's servers. The built-in fallback is restoring a deleted issue
  within 30 days. Whether to add an export or backup is roadmap H16.
- Through Orca's connection an agent's changes show as H. A separate identity would mean
  installing the agent as a Linear app, which is free; whether Orca can work that way is
  roadmap C25.

## 6. Where sandbox disks live. Default for now

**Decided by H, 2026-12-20:** leave sandbox disks in the default location for now. "I'm ok
with sbx storing at default folder for VDIs for now. I'll want to move it in future."

By default everything is under `%LOCALAPPDATA%\DockerSandboxes` on the system drive, as
virtual disk images. What follows is what was found about moving it, kept for when H comes
back to this.

**Found 2026-12-20:** Docker has no supported way to do this on Windows. An open issue on
its tracker asks for one. What exists:

| Method | State |
|---|---|
| `SANDBOXES_STORAGE_ROOT`, an environment variable | In `sbx` since 0.29.0. Seen working on macOS. Not known on Windows |
| A folder junction from the default location to another drive | Passed around by users. One reports it working, one reports it broken in newer versions |
| The installer's folder option | Moves the program only, not the data |

Whatever the method, the target drive must be NTFS. Recent versions refuse anything else.

**Inside a sandbox, seen 2026-12-21 on `lotus-workspace`:** `/` is a 20 GB disk, and
Docker's data, `/var/lib/docker`, is a separate 9.8 GB disk. Both are `sbx`'s defaults.
They are set only when a sandbox is created, by `DOCKER_SANDBOXES_ROOT_SIZE` and
`DOCKER_SANDBOXES_DOCKER_SIZE`, or for Docker's disk by the setting
`sandbox.disk.dockerVolume`; `sbx create` has no flag for either. The wizard does not ask
for a size: H ruled that a `lotus-workspace` need, not a general one
([decision](decisions/2026-12-21-setup-check-and-run-fixes.md#not-built-a-disk-size-for-the-sandbox)).

So a move would have to be tried on H's desktop first (roadmap C10). If neither method
works, the fallbacks are to cap each sandbox's disk sizes at creation, or to wait for
Docker. Moving later means moving existing sandboxes, or rebuilding them; the wizard can
rebuild a project's sandbox from its project file.

## 7. The wizard

`agentsetup.py` is a single-file script run with `uv run`. It was revised on 2026-12-20 to
the outline below, after H's go ("Commit as is, then start changes"), and again on
2026-12-21 after its first real run. The first version is commit `70c3771`; its tracking
parts implemented a design H rejected.

**State:** the version of 2026-12-20 ran for real on H's desktop, and its automatic steps
worked. Its by-hand steps described screens that Orca 1.4.315 does not have
([wizard-updates.md](wizard-updates.md)). The version of 2026-12-21 corrects those and adds
steps; it has been tested against stand-ins only (roadmap C40). Records:
[the revision](decisions/2026-12-20-wizard-revision.md),
[the run's fixes](decisions/2026-12-21-setup-check-and-run-fixes.md).

### Revised outline

_Proposed and agreed 2026-12-20, built the same day. Steps marked 12-21 were added or
rewritten after the first real run._

**Commands**

| Command | When | What |
|---|---|---|
| `machine` | Once per computer that hosts sandboxes | Checks the `sbx` version. Checks `sbx` holds no global GitHub secret. Runs `sbx setup ssh`. Installs Orca's skills into `sbx`'s shared store: all offered, each explained, the user ticks (12-21). Guides pairing Orca on the other devices. Moving sandbox storage is left out for now (section 6) |
| `project` | Once per project, and again whenever something changes | A sandbox and one or more repos. Steps below |
| `check` | Any time (12-21) | The setup check for a project: creates the issue through Orca, or prints it, then asks what was seen and saves it |
| `rotate` | When a token nears expiry | Replaces a project's GitHub token |
| `status` | Any time | Tools, this computer and its skills, projects, token expiry, by-hand steps left, the setup check's result |

**`project`, step by step**

| # | Step | Done by | Since |
|---|---|---|---|
| 1 | Project details: name, repos, Linear project link, sandbox size, extra hosts | Wizard asks, saves to the project file | 12-20 |
| 2 | Every repo: confirm it exists and H is an admin. Nothing is changed until all pass | Wizard | 12-20 |
| 3 | Each repo: add two rulesets, one on the default branch and one on tags | Wizard | 12-20 |
| 4 | Each repo: have GitHub delete a branch when its pull request merges. Asked once, default yes; a no is remembered | Wizard sets it | 12-21 |
| 5 | Each repo: a pull request adding the working agreement to `AGENTS.md`, a pointer in `CLAUDE.md`, and the pull request template | Wizard opens it, H merges | 12-20 |
| 6 | Check `sbx` holds no global GitHub secret | Wizard, read-only | 12-20 |
| 7 | Create the sandbox, with no host folders | Wizard | 12-20 |
| 8 | The agent's GitHub token: the project's repos only, Contents and Pull requests | H creates it and pastes it into `sbx` | 12-20 |
| 9 | Network: allow `api.linear.app`, plus the project file's hosts | Wizard | 12-21: Linear is always included |
| 10 | Clone each repo inside the sandbox, set the git identity, check access | Wizard | 12-20 |
| 11 | Ask the sandbox whether it can see the wizard's own repo. Warn if it can; H may record that it is deliberate | Wizard, read-only | 12-21 |
| 12 | Claude sign-in in the sandbox; an SSH check | H, guided | 12-20 |
| 13 | Add the sandbox to Orca as an SSH host, then each repo as a project on that host | H, guided | 12-21: rewritten to the labels of Orca 1.4.315; adding the projects was missing |
| 14 | Give the agent Linear access: a key for the team with Read and Write, connected in Orca for the sandbox's host | H, guided. The wizard never sees the key | 12-21 |
| 15 | Linear: the GitHub page reads as expected, the repos are in the Linear app's list on GitHub, the project exists, the pull request rules are as agreed | H, guided | 12-21: rewritten; the repo list is on GitHub, not in Linear |
| 16 | The setup check, per repo: a fixed issue, created by the wizard through Orca's command line on this computer, or printed for H to create when that is not possible; an agent started on it from Orca with nothing else; then nine things to tick. Saved with the date | Wizard creates the issue; H does the rest, guided | 12-21: replaces the free-form end-to-end check |

Steps 7 to 16 need `sbx`, so they run only on the computer that hosts sandboxes. What lives
inside a sandbox is forgotten when it is rebuilt, and those steps come up again: network,
clone, Claude sign-in, SSH check, Orca host, the Linear key, the setup check.

Every by-hand step ends by saying which versions its labels were read on, and what was not
seen on a screen. A yes/no answer is taken on Enter, and "Is this done?" defaults to no.

Removed from the first version: the `board` command, status labels, the board-sync
workflow, the `BOARD_TOKEN` step, the GitHub issue form, linking the repo to a board, and
adding issues to a board. `gh` now needs only the `repo` permission.

**What the pull request in step 4 does to a repo**

| File | Rule |
|---|---|
| `AGENTS.md` | The working agreement goes in as one section between two marker comments. If the file is missing it is created. Text outside the markers is never touched |
| `CLAUDE.md` | A short block between markers: one sentence pointing to `AGENTS.md`, and the line `@AGENTS.md`. If the file is missing it is created with only that. Text outside the markers is never touched. A file that already imports `AGENTS.md` is left alone |
| `.github/pull_request_template.md` | Added. A template the repo already has, without the wizard's marker, is left alone |

H, 2026-12-20: "agents.md is where it all goes, claude.md is just a pointer". Claude Code
reads `CLAUDE.md` and not `AGENTS.md`, so the pointer has to be an import (`@AGENTS.md`),
not only a link ([facts](facts.md#claude-code)). A file keeps its own line endings.

The wizard does not move a repo's existing `CLAUDE.md` text into `AGENTS.md`. For
`lotus-workspace` that is part of the first agent task, which starts from
`docs/first-run.md` in that repo (roadmap phase 9).

**The agent working agreement**, in `templates/working-agreement.md`:

- Your task is a Linear issue. Orca gives you its id and link; read it yourself with
  `orca linear issue --current --full` (12-21).
- What you may and may not do in Linear (12-21, section 5).
- Put the issue id in your branch name.
- Open a draft pull request early. Mark it ready when you want H's review. If H asks for
  changes, put it back to draft while you work.
- Keep issue ids out of commit messages.
- If you need a decision, stop and ask. Orca will flag it.
- Create a follow-up issue for work you found and did not do, and list it in the pull
  request (12-21).
- Leave branch clean-up to GitHub (12-21).
- **Start another agent only as a terminal agent in Orca, and close its terminal when you
  are done with it** (H, 12-21: "I want them to spawn as terminal agents … the
  orchestrating agent can close those agent terminal windows as well";
  [decision](decisions/2026-12-21-terminal-agents.md)). The reviewer is started this way.
- **Merge once H approves, and not before** (H, 2026-12-20: "once approved we'll allow
  them to merge. I want to be overseeing, but not dealing with all the minutae").
- **One issue is for one repo.** A feature that touches several repos is a parent issue
  with a sub-issue per repo; an agent that finds it needs a change elsewhere asks or lists
  it as follow-up.
- **A second agent reviews before H does** (H, 2026-12-20: "I want the second agent
  review"). Before a pull request is marked ready, an agent that did not write the change
  checks it, starting fresh, and the pull request records what it found. So "ready" means
  the agents have finished ([decision](decisions/2026-12-20-second-agent-review.md)).

How approval works, and its limit
([decision](decisions/2026-12-20-merge-and-sub-issues.md)):

- H approves by saying so in the agent's session, from Orca on any device. GitHub's own
  Approve button is not available: the agent opens pull requests as H, and GitHub does not
  let an account approve its own pull request.
- For the same reason a rule that requires an approval before merging cannot be switched
  on. The agreement is what holds the agent to "not before". If agents get their own
  GitHub identity (roadmap H7), H could approve on GitHub and a ruleset could require it.
- Approval covers the pull request as it stood. A push afterwards means asking again. This
  line was added with the change and is H's to drop.

**Settled by H on 2026-12-20:** one sandbox holds all of a project's repos; the Issues
permission is dropped; storage stays in the default location for now; the working agreement
lives in `AGENTS.md` and `CLAUDE.md` only points to it; agents merge after approval; one
issue per repo, with sub-issues for a feature that spans repos.

**Runs on the desktop.** 2026-12-20: both dry runs, then `machine` and `project` for real.
Every automatic step worked on Windows against real GitHub and `sbx` 0.57.0
([facts](facts.md#the-wizard-on-hs-desktop)). The update of 2026-12-21 has not been run
there.

**Open points**

- The steps added on 2026-12-21 on real tools (C40), and the skill names (C41).
- Whether a sandbox's own GitHub token survives removing and re-creating the sandbox
  (C33). The wizard assumes it does, and says what to run if the clone is refused.
- The wizard creating the setup-check issue through Orca's command line on Windows (C47).
- Three Orca screens the by-hand steps describe without having seen them (H37).

## 8. Toward agents that pick up work themselves. Open

H described where he wants this to end up on 2026-12-20
([project.md](project.md#the-workflow-h-wants-to-end-up-with)): he defines a feature, tasks
get created by him or an agent, agents pick them up, ask when they need him, review each
other's work, tell him when something is ready, merge when he accepts, and take other work
while they wait.

Set against what is built:

| Step in H's description | Today | What is missing |
|---|---|---|
| H defines a feature, sometimes with an AI | Works. Any agent session can help plan | — |
| "it or I then create a set of tasks" | H creates them. **Since 2026-12-21** an agent creates a follow-up issue for work it found and did not do | Breaking a feature into its first set of tasks is still H's, or a planning session's. Not yet seen: an agent creating an issue |
| "picked up by AI agents" | H starts each task from Orca: pick the issue, make a worktree | A dispatcher. Nothing starts an agent when an issue appears |
| "They ask me questions as needed" | The agent stops and asks in its session. Whether Orca's "Needs You" then shows for a sandbox was not reported from the first run (C28) | — |
| "implement, test" | Works, within what each repo can verify. `lotus-workspace` has no tests, only a render check | Per repo |
| "review each others work" | **In the working agreement since 2026-12-20:** a second agent reviews before a pull request is marked ready, and the result is written into the pull request. Since 2026-12-21 the reviewer runs in an Orca terminal of its own, which the author closes afterwards | Not yet seen working (C39). The reviewer is the same model as the author until a second kind of agent is added. All agents are H on GitHub, so a review is a note, never an approval |
| "tell me when it's finally ready" | Marking the pull request ready sets In Review in Linear; Orca notifies when an agent stops | — |
| "I accept, and they merge and move on" | Works as agreed today: H says so in the session, the agent merges | "In the session" assumes H goes to that session. With a dispatcher, accepting should be something an agent can see without that |
| "they might pull from other backlog items" | H can start more tasks at once, each in its own worktree | The dispatcher again. Also a per-repo limit: one dev environment may not serve several worktrees at once |

**The first real run added one row that was missing altogether:** an agent has to be able
to read its task. Orca hands over an id and a link. That is fixed
([decision](decisions/2026-12-21-agents-read-linear.md)).

So the path of one task is covered end to end. What is not covered is everything that
happens without H starting it: creating tasks, picking them up, and reviewing.

**A lead, not yet checked.** Orca appears to have added bots and automations in the week
of 2026-12-16: a named bot is started by a mention or a `bot:` label on a Linear issue, by
a GitHub mention, or on a schedule; it starts a fresh Claude Code session in a new
worktree, can run on an SSH target, returns a pull request, and puts decisions on a "Needs
you" list. That is the missing dispatcher, inside the tools already chosen. Everything in
this paragraph comes from a third-party article and a generated summary of Orca's source,
not from Orca's own docs and not from trying it ([facts](facts.md#orca)). What it needs in
the way of Linear and GitHub access, and whether event triggers pass through an Orca cloud
service, are unknown.

**Agreed by H, 2026-12-20:** review by a second agent goes in now. The dispatcher is a
to-do for later ("Dispatcher well add as a to-do item for later"). So the first project is
finished as built, with H starting each task from Orca, and trying Orca's bots waits for
roadmap phase 12.

## 9. Repos outside GitHub. Deferred

H: "There will be non github repos at some point but we can deal with those in the future."

What is known: `sbx` signs in to GitHub out of the box and to GitLab and Gitea through kits;
no Bitbucket kit was found. Everything in section 5 is GitHub-only. A repo hosted elsewhere
would need either its tasks kept on GitHub while its code lives elsewhere, or a different
tracker.
